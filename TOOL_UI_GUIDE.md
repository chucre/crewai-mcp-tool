# CrewAI Tool UI Configuration Guide

This guide explains how to configure your MCP Tool for the best UI experience in CrewAI platform.

## Understanding CrewAI Tool UI

When you publish a tool to CrewAI, the platform creates a configuration UI based on your tool's schema. There are two types of parameters:

### 1. Tool Configuration Parameters (Setup Time)

These are parameters set when **installing/configuring** the tool:
- Server URL
- Transport type  
- API keys
- Other connection settings

**How to configure:**
```python
# Option A: Environment variables (recommended)
export MCP_SERVER_URL="http://localhost:8001/mcp"
export MCP_TRANSPORT="streamable-http"
export MCP_API_KEY="your-api-key"

# Option B: Constructor parameters
tool = McpTool(
    url="http://localhost:8001/mcp",
    transport="streamable-http",
    headers={"Authorization": "Bearer token"}
)
```

### 2. Tool Execution Parameters (Runtime)

These are parameters the **agent provides when using** the tool:
- `tool_name`: Which MCP tool to execute
- `tool_arguments`: Arguments for that tool

**Defined in `args_schema`:**
```python
class McpToolInput(BaseModel):
    tool_name: str = Field(
        ...,
        description="Name of the tool to execute on the MCP server",
        examples=["search", "fetch_url"]
    )
    tool_arguments: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Arguments to pass to the tool",
        examples=[{"query": "AI trends"}]
    )
```

## What Creates the Nice UI?

The UI you see in CrewAI's tool editor is generated from:

### 1. `args_schema` - Execution Parameters

Using Pydantic's `Field` with rich descriptions:

```python
from pydantic import BaseModel, Field

class McpToolInput(BaseModel):
    tool_name: str = Field(
        ...,  # Required field
        description="Clear description of what this parameter does",
        examples=["example1", "example2"]  # Helps users understand
    )
    tool_arguments: Optional[Dict[str, Any]] = Field(
        default=None,  # Optional field with default
        description="Detailed explanation with format guidance",
        examples=[{"key": "value"}]  # Show expected format
    )

class McpTool(BaseTool):
    args_schema: type[BaseModel] = McpToolInput  # This creates the UI
```

### 2. Field Attributes That Improve UI

| Attribute | Purpose | Example |
|-----------|---------|---------|
| `description` | Shows help text in UI | `"The URL of your MCP server"` |
| `examples` | Provides example values | `["http://localhost:8001"]` |
| `default` | Sets default value | `default="streamable-http"` |
| `title` | Custom field label | `title="Server URL"` |
| `ge`, `le` | Numeric constraints | `ge=0, le=100` (0-100 range) |
| `regex` | String pattern validation | `regex=r"^https?://"` |
| `min_length`, `max_length` | String length limits | `min_length=1, max_length=255` |

### 3. Complete Example with Rich UI

```python
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, Dict, Any, Literal

class McpToolInput(BaseModel):
    """Input schema for MCP Tool - this creates the UI form."""
    
    tool_name: str = Field(
        ...,  # Required
        title="Tool Name",
        description=(
            "Name of the tool to execute on the MCP server. "
            "Common tools include 'search', 'fetch_url', 'analyze_data'. "
            "Check your MCP server documentation for available tools."
        ),
        examples=["search", "fetch_url", "analyze_data"],
        min_length=1,
        max_length=100
    )
    
    tool_arguments: Optional[Dict[str, Any]] = Field(
        default=None,
        title="Tool Arguments",
        description=(
            "Arguments to pass to the tool as key-value pairs. "
            "Format: {'parameter_name': 'value'}. "
            "Each tool has different required parameters."
        ),
        examples=[
            {"query": "AI trends", "limit": 10},
            {"url": "https://example.com", "timeout": 30},
            {"data": "sample text", "analyze_sentiment": True}
        ]
    )

class McpTool(BaseTool):
    name: str = "MCP Tool"
    description: str = (
        "Executes tools on a Model Context Protocol (MCP) server. "
        "Provides dynamic access to remote services and APIs."
    )
    args_schema: type[BaseModel] = McpToolInput
```

## Current MCP Tool UI Elements

Our `McpTool` currently provides:

### ✅ Execution Parameters (Visible in UI)

```python
class McpToolInput(BaseModel):
    tool_name: str = Field(
        ...,
        description="Name of the tool to execute on the MCP server",
        examples=["search", "fetch_url", "analyze_data"]
    )
    tool_arguments: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Arguments to pass to the tool as a dictionary",
        examples=[{"query": "AI trends"}]
    )
```

This creates an input form where users can:
- See clear descriptions
- View example values
- Understand the expected format

### ⚙️ Configuration Parameters (Set via Environment/Constructor)

These are configured during tool installation:

```bash
# Set these before using the tool
export MCP_SERVER_URL="http://localhost:8001/mcp"
export MCP_TRANSPORT="streamable-http"
export MCP_API_KEY="your-secret-key"
```

Or in constructor:
```python
tool = McpTool(
    url="http://localhost:8001/mcp",
    transport="streamable-http",
    headers={"Authorization": "Bearer token"}
)
```

## Advanced: Making Server URL Configurable in UI

If you want the server URL to be part of the runtime UI (so agents can change it), you would add it to `args_schema`:

```python
from pydantic import BaseModel, Field, HttpUrl

class McpToolInput(BaseModel):
    server_url: HttpUrl = Field(
        ...,
        title="MCP Server URL",
        description="URL of the MCP server to connect to",
        examples=["http://localhost:8001/mcp", "https://api.example.com/mcp"]
    )
    tool_name: str = Field(...)
    tool_arguments: Optional[Dict[str, Any]] = Field(default=None)
```

However, this means:
- ✅ Users can change server per execution
- ❌ More complex for agents to use
- ❌ Potentially less secure (URL exposed in prompts)

**Recommendation:** Keep server URL as environment variable for security and simplicity.

## Testing Your UI

To see how your tool UI looks:

1. **Publish the tool:**
   ```bash
   .venv/bin/crewai tool publish
   ```

2. **View in CrewAI platform:**
   - Go to https://app.crewai.com
   - Navigate to tools section
   - Your tool will show the UI generated from `args_schema`

3. **Test locally:**
   ```python
   from mcp_client_tool import McpTool
   import inspect
   
   tool = McpTool()
   # View the schema
   print(tool.args_schema.schema())
   ```

## Best Practices

### ✅ DO:
- Use clear, descriptive field descriptions
- Provide examples for complex fields
- Use appropriate types (`str`, `int`, `Dict`, etc.)
- Add validation where helpful (regex, min/max)
- Keep required fields minimal

### ❌ DON'T:
- Use vague descriptions like "input data"
- Forget examples for complex formats
- Make too many fields required
- Put sensitive data in `args_schema` (use env vars)
- Use overly complex nested structures

## Examples from CrewAI Tools

Here are patterns from successful CrewAI tools:

### Pattern 1: Simple String Input
```python
query: str = Field(
    ...,
    description="Search query to find information",
    examples=["AI trends 2024"]
)
```

### Pattern 2: Optional Configuration
```python
timeout: int = Field(
    default=30,
    description="Timeout in seconds",
    ge=1,
    le=300
)
```

### Pattern 3: Enum/Choice Field
```python
from typing import Literal

transport: Literal["http", "sse", "stdio"] = Field(
    default="http",
    description="Transport protocol to use"
)
```

### Pattern 4: Dictionary Input
```python
parameters: Dict[str, Any] = Field(
    default_factory=dict,
    description="Additional parameters as key-value pairs",
    examples=[{"key1": "value1", "key2": 42}]
)
```

## Summary

- **Runtime parameters** → `args_schema` → Creates UI form
- **Configuration parameters** → Constructor/Environment → Set once
- **Rich descriptions + examples** → Better UI experience
- **Pydantic Field options** → Validation and guidance
- **Keep it simple** → Only expose what's necessary

For our MCP Tool:
- ✅ Tool name and arguments are in `args_schema` (good!)
- ✅ Server URL is in environment variables (secure!)
- ✅ Clear descriptions and examples (helpful!)
- ✅ Optional parameters with defaults (flexible!)

The UI should now render nicely in CrewAI platform! 🎉

