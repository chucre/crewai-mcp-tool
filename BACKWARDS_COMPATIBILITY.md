# Backwards Compatibility - v0.3.1

## Summary

Version 0.3.1 adds a backwards compatibility alias so that code using the old `McpClientTool` class name will continue to work.

## The Problem

In v0.2.0, we renamed the class:
- **Old**: `McpClientTool`
- **New**: `McpTool`

This broke existing code that was using the old import:
```python
from mcp_client_tool.tool import McpClientTool  # ❌ Broken in v0.2.0-0.3.0
```

## The Solution

In v0.3.1, we added a backwards compatibility alias:

```python
# At the end of tool.py
McpClientTool = McpTool
```

Now both imports work:

```python
# Old way (still works!)
from mcp_client_tool.tool import McpClientTool

# New way (recommended)
from mcp_client_tool import McpTool
```

## What Changed in v0.3.1

### 1. Added Alias in `tool.py`

```python
# Backwards compatibility alias
# McpClientTool was renamed to McpTool in v0.2.0
# This alias ensures existing code continues to work
McpClientTool = McpTool
```

### 2. Exported in `__init__.py`

```python
from .tool import McpTool, McpToolsFactory, McpClientTool

__all__ = ['McpTool', 'McpToolsFactory', 'McpClientTool']
```

## Both Names Work Identically

They are **exactly the same class**:

```python
from mcp_client_tool import McpTool, McpClientTool

print(McpClientTool is McpTool)  # True

tool1 = McpTool(server_url='http://test.com')
tool2 = McpClientTool(server_url='http://test.com')

# Both create the same type of object
print(type(tool1) == type(tool2))  # True
print(tool1.__class__.__name__)    # 'McpTool'
print(tool2.__class__.__name__)    # 'McpTool'
```

## Compatibility Matrix

| Version | McpTool | McpClientTool | Notes |
|---------|---------|---------------|-------|
| 0.1.0 | ❌ | ✅ | Original name |
| 0.2.0 | ✅ | ❌ | Breaking change |
| 0.3.0 | ✅ | ❌ | Breaking change |
| 0.3.1+ | ✅ | ✅ | Backwards compatible! |

## Migration Path

### If You're Using Old Code

**No changes needed!** Your code will continue to work:

```python
from mcp_client_tool.tool import McpClientTool  # ✅ Works in v0.3.1+

tool = McpClientTool(server_url='http://localhost:8001/mcp')
```

### If You Want to Update

Update your imports to use the new name:

```python
# Old
from mcp_client_tool.tool import McpClientTool

# New (recommended)
from mcp_client_tool import McpTool
```

**Benefits of updating:**
- Uses the current, official class name
- Clearer in documentation and examples
- Future-proof (alias may be removed in v2.0)

## Deprecation Plan

The `McpClientTool` alias is **not marked as deprecated** in v0.3.1 because:
1. It was causing immediate breakage for users
2. No warning system was in place before removal
3. We want to give users time to migrate

**Future plan:**
- **v0.3.1+**: Both names work, no warnings
- **v0.4.0**: Add deprecation warning when using `McpClientTool`
- **v1.0.0**: Keep alias, add stronger warnings in docs
- **v2.0.0**: Consider removing (with clear migration guide)

## For CrewAI Agent Creators

If you're creating agents that use this tool, both names work:

```python
# In your crew.py - both work
from mcp_client_tool.tool import McpClientTool  # Old style
from mcp_client_tool import McpTool             # New style

# Both create the same tool
tool = McpClientTool(server_url='http://localhost:8001/mcp')
# or
tool = McpTool(server_url='http://localhost:8001/mcp')
```

## Testing Backwards Compatibility

You can verify it works:

```python
from mcp_client_tool.tool import McpClientTool
from mcp_client_tool import McpTool

# They're the same class
assert McpClientTool is McpTool

# Both work identically
tool1 = McpClientTool(server_url='http://test.com')
tool2 = McpTool(server_url='http://test.com')

assert type(tool1) == type(tool2)
assert tool1.name == tool2.name
```

## Summary

✅ **Old code using `McpClientTool` works again in v0.3.1**  
✅ **New code should use `McpTool`** (recommended)  
✅ **No breaking changes for existing users**  
✅ **Smooth migration path available**

---

**If you encountered the "cannot import name 'McpClientTool'" error, upgrading to v0.3.1 will fix it!**

