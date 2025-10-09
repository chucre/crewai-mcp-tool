# Changelog v0.3.0 - Enhanced UI Inputs

## Summary

Added **configuration inputs** to make the tool fully configurable through CrewAI's UI, in addition to the existing execution inputs.

## What Changed

### ✅ Added Configuration Inputs (Tool Setup UI)

**Before v0.3.0:**
- Server URL only via environment variables or constructor
- No UI fields for tool configuration

**After v0.3.0:**
- Server URL and transport now appear as **configuration fields in CrewAI UI**
- Still support environment variables and constructor (backwards compatible)

### New Class Fields

```python
class McpTool(BaseTool):
    # NEW: Configuration inputs (appear in tool setup UI)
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
    
    # EXISTING: Execution inputs (appear when tool runs)
    args_schema: type[BaseModel] = McpToolInput
```

## Two Types of Inputs

### 1. Configuration Inputs (Setup Time) ⚙️

**Where They Appear:** Tool installation/configuration UI in CrewAI platform

**Fields:**
- `server_url` - URL of the MCP server
- `transport` - Transport protocol (streamable-http, sse, stdio)

**Set By:** Users during tool installation  
**Frequency:** Once (or when reconfiguring)  
**Purpose:** Connection settings, credentials, tool behavior

### 2. Execution Inputs (Runtime) 🏃

**Where They Appear:** Tool execution form when agents use the tool

**Fields:**
- `tool_name` - Which MCP tool to execute
- `tool_arguments` - Arguments for that tool

**Set By:** Agents during tool execution  
**Frequency:** Every time the tool runs  
**Purpose:** Dynamic task data

## UI Experience

### Tool Configuration (Setup)
```
MCP Tool Configuration
├─ Server URL
│  └─ URL of the MCP server to connect to
│     Example: http://localhost:8001/mcp
│     [                                    ]
│
└─ Transport
   └─ Transport protocol: streamable-http, sse, or stdio
      Default: streamable-http
      [streamable-http ▼]
```

### Tool Execution (Runtime)
```
Execute MCP Tool
├─ Tool Name (required)
│  └─ Name of the tool to execute on the MCP server
│     Examples: search, fetch_url, analyze_data
│     [                                    ]
│
└─ Tool Arguments (optional)
   └─ Arguments to pass to the tool
      Example: {"query": "AI trends"}
      [                                    ]
```

## Backwards Compatibility

✅ **Fully backwards compatible!**

### Old Way Still Works:
```python
# Via environment variables
import os
os.environ['MCP_SERVER_URL'] = 'http://localhost:8001/mcp'
tool = McpTool()

# Via constructor
tool = McpTool(server_url='http://localhost:8001/mcp')
```

### New Way (via UI fields):
```python
# Fields are set via CrewAI UI during tool installation
# Or still via constructor
tool = McpTool(
    server_url='http://localhost:8001/mcp',
    transport='streamable-http'
)
```

### Priority Order:
1. Constructor parameter (`server_url=...`)
2. Class field value (from UI or direct assignment)
3. Environment variable (`MCP_SERVER_URL`)

## Migration Guide

### From v0.2.0 to v0.3.0

**No code changes required!** But you can now benefit from:

1. **UI Configuration**: Users can configure server URL in CrewAI platform UI
2. **Better Discovery**: Configuration fields show up with descriptions and examples
3. **Clearer Separation**: Setup vs execution inputs are distinct

### Parameter Name Change

The constructor parameter changed from `url` to `server_url` for consistency:

```python
# Old (still works via **kwargs)
tool = McpTool(url='http://localhost:8001/mcp')

# New (recommended)
tool = McpTool(server_url='http://localhost:8001/mcp')
```

## Files Changed

1. **`src/mcp_client_tool/tool.py`**
   - Added `server_url` and `transport` as class fields with `Field` descriptors
   - Updated `__init__` to use `server_url` parameter (was `url`)
   - Enhanced field resolution to check parameter → class field → env var

2. **`src/mcp_client_tool/__init__.py`**
   - Updated version to `0.3.0`

3. **`pyproject.toml`**
   - Updated version to `0.3.0`
   - Changed name from `mcp-client-tool` to `mcp_client_tool`

4. **New Documentation**
   - `TOOL_INPUTS_GUIDE.md` - Comprehensive guide on both input types
   - `CHANGELOG_v0.3.0.md` - This file

## Benefits

### For Users 👥
- ✅ Can configure server URL through CrewAI UI
- ✅ See clear descriptions and examples during setup
- ✅ Don't need to know about environment variables
- ✅ Tool is self-documenting

### For Agents 🤖
- ✅ Clearer separation: setup vs execution
- ✅ Only see relevant inputs during execution
- ✅ Better validation and error messages
- ✅ More intuitive tool usage

### For Developers 👨‍💻
- ✅ Standard CrewAI patterns
- ✅ Better UI rendering
- ✅ Backwards compatible
- ✅ Flexible configuration options

## Example Usage

### Setup (Once)
```python
from mcp_client_tool import McpTool

# Configure during tool creation
tool = McpTool(
    server_url="http://localhost:8001/mcp",
    transport="streamable-http"
)

# Or via UI when publishing to CrewAI platform
```

### Execution (Many Times)
```python
from crewai import Agent, Task, Crew

agent = Agent(
    role='Research Assistant',
    tools=[tool],
    verbose=True
)

task = Task(
    description='Use the MCP tool to search for AI trends',
    agent=agent,
    expected_output='Research findings'
)

# Agent provides execution inputs:
# - tool_name: "search"
# - tool_arguments: {"query": "AI trends"}
```

## Testing

Test the new configuration fields:

```bash
python -c "
from mcp_client_tool import McpTool

# Test configuration fields
tool = McpTool(server_url='http://test.com', transport='sse')
print(f'✓ Server URL: {tool.server_url}')
print(f'✓ Transport: {tool.transport}')

# Test execution inputs schema
import json
schema = tool.args_schema.schema()
print('✓ Execution inputs:', list(schema['properties'].keys()))
"
```

## Next Steps

1. **Publish to CrewAI**: `crewai tool publish`
2. **Test in UI**: Configure server_url through CrewAI platform
3. **Use with Agents**: Execute tools with dynamic inputs
4. **Feedback**: Improve based on user experience

## References

- See `TOOL_INPUTS_GUIDE.md` for detailed explanation
- See `README.md` for usage examples
- See `examples/` for working code samples

---

**Version 0.3.0 brings better UI integration and clearer input separation! 🎉**

