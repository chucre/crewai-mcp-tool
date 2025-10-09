# Changelog v0.3.1 - Backwards Compatibility Fix

## 🐛 Bug Fix Release

This release restores backwards compatibility for the `McpClientTool` class name that was removed in v0.2.0.

## The Issue

Users upgrading from v0.1.0 to v0.2.0+ encountered this error:

```
ImportError: cannot import name 'McpClientTool' from 'mcp_client_tool.tool'
```

This broke existing code that used:
```python
from mcp_client_tool.tool import McpClientTool
```

## The Fix

Added a backwards compatibility alias in v0.3.1:

```python
# In tool.py
McpClientTool = McpTool  # Alias for backwards compatibility
```

## What's Changed

### ✅ Added

1. **Backwards Compatibility Alias**
   - `McpClientTool` now works as an alias for `McpTool`
   - Both class names point to the same implementation
   - No functionality differences

2. **Export in `__init__.py`**
   - `McpClientTool` is now exported alongside `McpTool`
   - Can import from both locations

3. **Documentation**
   - Added `BACKWARDS_COMPATIBILITY.md` explaining the alias
   - Updated `MIGRATION.md` with backwards compatibility note
   - Updated `CHANGELOG_v0.3.1.md` (this file)

### 🔧 Technical Changes

**File: `src/mcp_client_tool/tool.py`**
```python
# Added at end of file
McpClientTool = McpTool
```

**File: `src/mcp_client_tool/__init__.py`**
```python
# Before
from .tool import McpTool, McpToolsFactory
__all__ = ['McpTool', 'McpToolsFactory']

# After
from .tool import McpTool, McpToolsFactory, McpClientTool
__all__ = ['McpTool', 'McpToolsFactory', 'McpClientTool']
```

## Usage

Both imports now work identically:

```python
# Old style (v0.1.0) - works again! ✅
from mcp_client_tool.tool import McpClientTool

# New style (v0.2.0+) - recommended ✅
from mcp_client_tool import McpTool

# They're the same class
assert McpClientTool is McpTool  # True
```

## Migration

### No Action Required

If your code uses `McpClientTool`, it will work without changes:

```python
# This works in v0.3.1+ ✅
from mcp_client_tool.tool import McpClientTool

tool = McpClientTool(server_url='http://localhost:8001/mcp')
```

### Optional: Update to New Name

For future-proofing, consider updating to `McpTool`:

```python
# Old
from mcp_client_tool.tool import McpClientTool

# New (recommended)
from mcp_client_tool import McpTool
```

## Breaking Changes

None! This release is fully backwards compatible with v0.1.0.

## Compatibility

| Version | McpClientTool | McpTool | Status |
|---------|---------------|---------|--------|
| 0.1.0 | ✅ | ❌ | Original |
| 0.2.0 | ❌ | ✅ | **Breaking** |
| 0.3.0 | ❌ | ✅ | **Breaking** |
| 0.3.1 | ✅ | ✅ | **Fixed!** |

## Testing

Verified that both class names work:

```bash
python -c "
from mcp_client_tool.tool import McpClientTool
from mcp_client_tool import McpTool

print('✓ Both imports work')
print(f'✓ Same class: {McpClientTool is McpTool}')

tool = McpClientTool(server_url='http://test.com')
print(f'✓ Tool created: {tool.name}')
"
```

Output:
```
✓ Both imports work
✓ Same class: True
✓ Tool created: MCP Tool
```

## Upgrade Instructions

### From v0.1.0

```bash
pip install --upgrade mcp-client-tool>=0.3.1
```

Your code will work without changes!

### From v0.2.0 or v0.3.0

```bash
pip install --upgrade mcp-client-tool>=0.3.1
```

If you updated imports to use `McpTool`, they'll continue working.  
If you had legacy code with `McpClientTool`, it will work again.

## Known Issues

None

## Future Plans

- v0.4.0: May add deprecation warning for `McpClientTool` (but it will still work)
- v1.0.0: Keep both names available
- v2.0.0: Potentially remove alias (with clear migration guide)

For now, both names are fully supported with no warnings.

## Thanks

Thanks to users who reported the import error! This backwards compatibility fix ensures smooth upgrades for everyone.

---

**v0.3.1 fixes the breaking change from v0.2.0 - upgrade now!** 🎉

