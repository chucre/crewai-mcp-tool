# CrewAI Tool Inputs Guide

This guide explains the **two types of inputs** in CrewAI tools and how they appear in the UI.

## Overview

CrewAI tools have two distinct types of inputs:

1. **Configuration Inputs** (Setup Time) - Class-level fields
2. **Execution Inputs** (Runtime) - `args_schema` fields

## 1. Configuration Inputs (Tool Setup)

These are **class-level fields** that appear when **installing/configuring the tool** in CrewAI platform.

### Purpose
- Set once during tool installation
- Configure connections, credentials, API keys
- Define tool behavior settings
- Usually don't change between executions

### Implementation

Define as **class fields** with `Field` descriptors:

```python
from crewai.tools import BaseTool
from pydantic import Field

class McpTool(BaseTool):
    name: str = "MCP Tool"
    description: str = "Tool description"
    
    # Configuration inputs (shown during tool setup)
    server_url: Optional[str] = Field(
        default=None,
        description="URL of the MCP server to connect to",
        examples=["http://localhost:8001/mcp"]
    )
    
    transport: str = Field(
        default="streamable-http",
        description="Transport protocol to use",
        examples=["streamable-http", "sse", "stdio"]
    )
```

### In CrewAI UI

These appear in the **"Tool Configuration"** or **"Customize (Optional)"** section:

```
Tool Configuration
├─ Server URL
│  └─ URL of the MCP server to connect to
│     Example: http://localhost:8001/mcp
│
└─ Transport
   └─ Transport protocol to use
      Default: streamable-http
      Examples: streamable-http, sse, stdio
```

### Access in Code

```python
def __init__(self, server_url=None, transport="streamable-http", **kwargs):
    super().__init__(server_url=server_url, transport=transport, **kwargs)
    # Access via self.server_url or self.transport
    self._server_url = server_url or self.server_url or os.environ.get('MCP_SERVER_URL')
```

## 2. Execution Inputs (Runtime)

These are **`args_schema` fields** that appear when **agents execute the tool**.

### Purpose
- Provided by agents during tool execution
- Different for each tool call
- The actual task parameters
- What the tool needs to perform its action

### Implementation

Define as **Pydantic model** assigned to `args_schema`:

```python
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

class McpToolInput(BaseModel):
    """Execution inputs - provided when tool runs"""
    
    tool_name: str = Field(
        ...,  # Required
        description="Name of the tool to execute on the MCP server",
        examples=["search", "fetch_url", "analyze_data"]
    )
    
    tool_arguments: Optional[Dict[str, Any]] = Field(
        default=None,  # Optional
        description="Arguments to pass to the tool",
        examples=[{"query": "AI trends"}, {"url": "https://example.com"}]
    )

class McpTool(BaseTool):
    # ... configuration fields ...
    
    # Execution inputs (shown during tool usage)
    args_schema: type[BaseModel] = McpToolInput
    
    def _run(self, tool_name: str, tool_arguments: Optional[Dict] = None):
        # These parameters come from args_schema
        pass
```

### In CrewAI UI

These appear in the **"Tool Execution"** or **main input form**:

```
Execute MCP Tool
├─ Tool Name (required)
│  └─ Name of the tool to execute on the MCP server
│     Examples: search, fetch_url, analyze_data
│
└─ Tool Arguments (optional)
   └─ Arguments to pass to the tool
      Examples: {"query": "AI trends"}
      Default: null
```

### Access in Code

```python
def _run(self, tool_name: str, tool_arguments: Optional[Dict] = None):
    # Parameters come directly from args_schema
    # Agents provide these when calling the tool
    print(f"Executing {tool_name} with {tool_arguments}")
```

## Complete Example

Here's our MCP Tool with both types of inputs:

```python
from crewai.tools import BaseTool
from pydantic import BaseModel, Field, PrivateAttr
from typing import Optional, Dict, Any

# Execution inputs schema
class McpToolInput(BaseModel):
    """Runtime inputs - what agents provide"""
    tool_name: str = Field(
        ...,
        description="Name of the tool to execute",
        examples=["search", "fetch_url"]
    )
    tool_arguments: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Arguments for the tool",
        examples=[{"query": "AI trends"}]
    )

class McpTool(BaseTool):
    """MCP Tool with both configuration and execution inputs"""
    
    name: str = "MCP Tool"
    description: str = "Executes tools on an MCP server"
    
    # ═══════════════════════════════════════════════
    # Configuration Inputs (Tool Setup)
    # ═══════════════════════════════════════════════
    server_url: Optional[str] = Field(
        default=None,
        description="URL of the MCP server to connect to",
        examples=["http://localhost:8001/mcp"]
    )
    
    transport: str = Field(
        default="streamable-http",
        description="Transport protocol: streamable-http, sse, or stdio",
        examples=["streamable-http", "sse", "stdio"]
    )
    
    # ═══════════════════════════════════════════════
    # Execution Inputs (Tool Runtime)
    # ═══════════════════════════════════════════════
    args_schema: type[BaseModel] = McpToolInput
    
    # ═══════════════════════════════════════════════
    # Private attributes (not shown in UI)
    # ═══════════════════════════════════════════════
    _connection: Optional[Any] = PrivateAttr(default=None)
    
    def __init__(self, server_url=None, transport="streamable-http", **kwargs):
        """Initialize with configuration inputs"""
        super().__init__(server_url=server_url, transport=transport, **kwargs)
        self._server_url = server_url or self.server_url
        self._transport = transport or self.transport
    
    def _run(self, tool_name: str, tool_arguments: Optional[Dict] = None):
        """Execute with execution inputs"""
        # Configuration: self._server_url, self._transport
        # Execution: tool_name, tool_arguments
        return f"Executing {tool_name} on {self._server_url}"
```

## Comparison Table

| Feature | Configuration Inputs | Execution Inputs |
|---------|---------------------|------------------|
| **When Set** | Tool installation/setup | Each tool execution |
| **How Defined** | Class-level `Field` | `args_schema` Pydantic model |
| **Who Provides** | User during setup | Agent during execution |
| **Frequency** | Once (or rarely changed) | Every time tool runs |
| **Examples** | `server_url`, `api_key`, `transport` | `tool_name`, `query`, `data` |
| **UI Section** | "Tool Configuration" / "Customize" | "Tool Execution" / Main form |
| **Access In Code** | `self.field_name` | Method parameters |
| **Can Use Env Vars** | Yes (as fallback) | No (must be provided) |

## When to Use Each

### Use Configuration Inputs For:
- ✅ API endpoints/URLs
- ✅ Authentication credentials
- ✅ Connection settings
- ✅ Tool behavior options
- ✅ Timeouts and limits
- ✅ Feature flags

### Use Execution Inputs For:
- ✅ Search queries
- ✅ Data to process
- ✅ Commands to execute
- ✅ Parameters that change each call
- ✅ User-specific input
- ✅ Dynamic content

## The `crew_inputs` Parameter

**Note**: The `crew_inputs` parameter you found is **different** - it's only for `InvokeCrewAIAutomationTool`:

```python
from crewai_tools import InvokeCrewAIAutomationTool

# This is for invoking OTHER crews, not for defining YOUR tool inputs
tool = InvokeCrewAIAutomationTool(
    crew_inputs={  # ← For defining inputs to the crew being invoked
        "year": Field(..., description="Year for report"),
        "region": Field(default="global", description="Region")
    }
)
```

This is used when you're creating a tool that **calls another CrewAI automation**. For your own tool, use `args_schema`.

## Best Practices

### ✅ DO:

1. **Configuration inputs**: Use for stable settings
   ```python
   server_url: str = Field(description="Your MCP server URL")
   ```

2. **Execution inputs**: Use for dynamic data
   ```python
   class ToolInput(BaseModel):
       query: str = Field(description="Search query")
   ```

3. **Provide defaults** for optional config
   ```python
   timeout: int = Field(default=30, description="Timeout in seconds")
   ```

4. **Use environment variables** as fallback
   ```python
   self._url = server_url or os.environ.get('MCP_SERVER_URL')
   ```

5. **Rich descriptions** for both types
   ```python
   description="Clear explanation with examples"
   examples=["example1", "example2"]
   ```

### ❌ DON'T:

1. **Don't put execution data in configuration**
   ```python
   # ❌ Bad: query changes every time
   search_query: str = Field(description="Query")
   ```

2. **Don't put credentials in execution inputs**
   ```python
   # ❌ Bad: API key should be config
   class ToolInput(BaseModel):
       api_key: str = Field(...)  # Wrong place!
   ```

3. **Don't duplicate information**
   ```python
   # ❌ Bad: Same info in both places
   server_url: str = Field(...)  # Config
   class ToolInput(BaseModel):
       server_url: str = Field(...)  # Execution - redundant!
   ```

## Summary

For MCP Tool v0.3.0:

### Configuration Inputs (Setup) ⚙️
```python
server_url: Optional[str] = Field(...)  # Where to connect
transport: str = Field(...)             # How to connect
```

### Execution Inputs (Runtime) 🏃
```python
class McpToolInput(BaseModel):
    tool_name: str = Field(...)                    # What to execute
    tool_arguments: Optional[Dict] = Field(...)    # With what data
```

This separation makes your tool:
- ✅ Easy to configure once
- ✅ Flexible to use many times
- ✅ Clear in the UI
- ✅ Secure (credentials in config, not execution logs)

---

**Your tool now has both types of inputs configured correctly!** 🎉

