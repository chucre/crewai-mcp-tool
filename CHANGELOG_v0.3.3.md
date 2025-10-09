# Changelog v0.3.3 - Runtime Configuration & Connection Pooling

## 🚀 Major Enhancement Release

This release makes the tool **100% optional** to configure and adds **connection pooling** for efficiency.

## The Problem Solved

Previously, the tool required a server URL during initialization:
```python
McpClientTool()  # ❌ Error: MCP server URL must be provided
```

This broke agent workflows where agents couldn't provide configuration at tool creation time.

## The Solution

### 1. Runtime Configuration ⚡

Server URL is now accepted **at execution time**, not initialization time:

```python
# Create tool without any configuration
tool = McpClientTool()  # ✅ Works!

# Provide server URL when executing
result = tool._run(
    server_url="http://localhost:8001/mcp",
    tool_name="search",
    tool_arguments={"query": "AI"}
)
```

### 2. Connection Pooling 🔄

Connections are cached and reused per (server_url, transport) combination:

```python
# First call - creates connection
tool._run(server_url="http://server1.com", tool_name="search", ...)

# Second call - reuses cached connection ✨
tool._run(server_url="http://server1.com", tool_name="fetch", ...)

# Different URL - creates new connection
tool._run(server_url="http://server2.com", tool_name="analyze", ...)
```

## What Changed

### ✅ New Features

1. **Optional Initialization**
   - Tool can be created without any parameters
   - No validation errors during `__init__`
   - Configuration deferred to execution time

2. **Runtime Server URL**
   - `server_url` added to `args_schema` (execution inputs)
   - `transport` added to `args_schema` (execution inputs)
   - Agents provide URL when calling the tool

3. **Connection Pooling**
   - Class-level cache: `_connection_cache`
   - Keyed by `(server_url, transport)` tuple
   - Automatically reuses connections
   - No manual connection management needed

4. **Flexible Configuration Priority**
   ```
   1. Runtime parameters (highest priority)
      ↓
   2. Tool configuration fields
      ↓
   3. Constructor parameters
      ↓
   4. Environment variables (lowest priority)
   ```

### 🔧 Technical Changes

**File: `src/mcp_client_tool/tool.py`**

1. **Updated `McpToolInput`**
   ```python
   class McpToolInput(BaseModel):
       server_url: Optional[str] = Field(...)  # NEW
       transport: Optional[str] = Field(...)   # NEW
       tool_name: str = Field(...)
       tool_arguments: Optional[Dict] = Field(...)
   ```

2. **Added Connection Cache**
   ```python
   class McpTool(BaseTool):
       _connection_cache: ClassVar[Dict[tuple, MCPServerAdapter]] = {}
   ```

3. **Removed Validation in `__init__`**
   ```python
   # OLD: Raised ValueError if no server_url
   # NEW: Stores None, defers to runtime
   self._default_server_url = server_url or None  # OK!
   ```

4. **New `_get_connection` Method**
   ```python
   def _get_connection(self, server_url: str, transport: str):
       """Get or create cached connection."""
       cache_key = (server_url, transport)
       if cache_key in self._connection_cache:
           return self._connection_cache[cache_key]
       # Create and cache new connection
   ```

5. **Updated `_run` Signature**
   ```python
   def _run(
       self,
       tool_name: str,
       server_url: Optional[str] = None,    # NEW
       transport: Optional[str] = None,     # NEW
       tool_arguments: Optional[Dict] = None
   ):
   ```

6. **Added Cache Cleanup Method**
   ```python
   @classmethod
   def clear_connection_cache(cls):
       """Clear all cached connections."""
   ```

### 📝 Updated Args Schema

The tool now accepts these execution parameters:

| Parameter | Required | Description |
|-----------|----------|-------------|
| `server_url` | No | Runtime server URL (overrides defaults) |
| `transport` | No | Runtime transport (overrides defaults) |
| `tool_name` | **Yes** | Tool to execute |
| `tool_arguments` | No | Tool arguments |

## Usage Examples

### Example 1: Pure Runtime Configuration

```python
from mcp_client_tool import McpClientTool

# Create without any configuration
tool = McpClientTool()

# Use with runtime configuration
result = tool._run(
    server_url="http://localhost:8001/mcp",
    transport="streamable-http",
    tool_name="search",
    tool_arguments={"query": "AI trends"}
)
```

### Example 2: Default + Runtime Override

```python
# Set default
tool = McpClientTool(server_url="http://default-server.com")

# Use default
tool._run(tool_name="search", tool_arguments={"query": "AI"})

# Override for specific call
tool._run(
    server_url="http://other-server.com",  # Override
    tool_name="fetch"
)
```

### Example 3: Multiple Servers (Connection Pooling)

```python
tool = McpClientTool()

# Call to server 1 - creates connection
tool._run(server_url="http://server1.com", tool_name="search", ...)

# Call to server 2 - creates new connection
tool._run(server_url="http://server2.com", tool_name="analyze", ...)

# Call to server 1 again - reuses first connection! ✨
tool._run(server_url="http://server1.com", tool_name="fetch", ...)
```

### Example 4: Environment Variables as Fallback

```bash
export MCP_SERVER_URL="http://default.com"
```

```python
tool = McpClientTool()  # Uses env var as default

# Use default from env
tool._run(tool_name="search", ...)

# Or override
tool._run(server_url="http://override.com", tool_name="search", ...)
```

## Configuration Priority

When resolving server URL:

```
1. Runtime parameter (server_url in _run call)
   ↓ (if None)
2. Tool configuration field (server_url in __init__)
   ↓ (if None)
3. Constructor parameter (server_url in __init__)
   ↓ (if None)
4. Environment variable (MCP_SERVER_URL)
   ↓ (if None)
5. Error message with helpful instructions
```

## Migration from v0.3.2

### No Changes Needed!

v0.3.3 is **fully backwards compatible**:

```python
# v0.3.2 style - still works! ✅
tool = McpClientTool(server_url="http://localhost:8001/mcp")
tool._run(tool_name="search", ...)

# v0.3.3 style - also works! ✅
tool = McpClientTool()
tool._run(server_url="http://localhost:8001/mcp", tool_name="search", ...)
```

### Optional: Leverage New Features

You can now:
- Remove server URL from initialization
- Provide different URLs per execution
- Benefit from automatic connection pooling

## Breaking Changes

None! This is a fully backwards compatible release.

## Connection Cache Management

### Automatic Management

Connections are automatically:
- Created on first use
- Cached per (URL, transport)
- Reused across calls
- Kept alive until process ends

### Manual Cleanup (Optional)

```python
# Clear all cached connections
McpTool.clear_connection_cache()
```

Useful for:
- Testing
- Long-running processes
- Memory management

## Performance Benefits

### Before v0.3.3
```python
# Each call creates new connection 😞
tool._run(...)  # Connect
tool._run(...)  # Connect again
tool._run(...)  # Connect again
```

### After v0.3.3
```python
# Connections cached and reused! 🚀
tool._run(...)  # Connect
tool._run(...)  # Reuse ✨
tool._run(...)  # Reuse ✨
```

## Error Handling

If no server URL is available at runtime:

```python
tool = McpClientTool()  # No default

tool._run(tool_name="search")  # No server_url provided

# Returns helpful error message:
# "Error: MCP server URL not provided.
#  Please provide server_url in the tool call,
#  configure it in tool settings,
#  or set MCP_SERVER_URL environment variable.
#  Example: server_url='http://localhost:8001/mcp'"
```

## Testing

Test the new features:

```bash
python -c "
from mcp_client_tool import McpClientTool

# Test: Create without config
tool = McpClientTool()
print('✅ Created without config')

# Test: Connection cache exists
print(f'✅ Cache available: {hasattr(McpClientTool, \"_connection_cache\")}')

# Test: Args schema includes server_url
schema = tool.args_schema.schema()
print(f'✅ server_url in schema: {\"server_url\" in schema[\"properties\"]}')
"
```

## Benefits

### For Agents 🤖
- ✅ No configuration required at tool creation
- ✅ Can use different servers per execution
- ✅ Flexible and dynamic

### For Users 👥
- ✅ Can set defaults once
- ✅ Can override per execution
- ✅ Multiple configuration options

### For Performance ⚡
- ✅ Connections automatically pooled
- ✅ No redundant connections
- ✅ Efficient resource usage

## Summary

**v0.3.3 makes MCP Tool truly flexible:**

```python
# All of these work! ✨

# Pure runtime
McpClientTool()._run(server_url="...", tool_name="...")

# With default
McpClientTool(server_url="...")._run(tool_name="...")

# With env var
export MCP_SERVER_URL="..."
McpClientTool()._run(tool_name="...")

# With override
McpClientTool(server_url="default")._run(
    server_url="override",
    tool_name="..."
)
```

---

**v0.3.3: Configuration when you need it, where you need it! 🎉**

