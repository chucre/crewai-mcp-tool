# Migration Guide: v0.1.0 → v0.3.1

## ⚠️ IMPORTANT: Backwards Compatibility Restored in v0.3.1

**If you're upgrading from v0.1.0, you have two options:**

### Option 1: Keep Using Old Name (No Changes Required)
As of v0.3.1, `McpClientTool` works again! Simply upgrade to v0.3.1+:
```python
from mcp_client_tool.tool import McpClientTool  # ✅ Works in v0.3.1+
```

### Option 2: Migrate to New Name (Recommended)
Update your imports to use the new `McpTool`:
```python
from mcp_client_tool import McpTool  # New recommended way
```

---

This guide helps you migrate from the old `McpClientTool` implementation to the new `McpTool` (or continue using the old name via backwards compatibility).

## What Changed

### Architecture
- **Old**: Custom MCP client implementation using `mcp.client.stdio`
- **New**: Wrapper around CrewAI's built-in `MCPServerAdapter`

### Connectivity
- **Old**: stdio transport only (local processes)
- **New**: HTTP/SSE transport (remote servers), with stdio support

### Tool Access
- **Old**: Single tool that executes MCP tools by name
- **New**: Factory that returns individual MCP tools directly

## Breaking Changes

### 1. Classes Removed
- `McpClientTool` - removed
- `McpClientToolSimple` - removed

### 2. New Class
- `McpToolsFactory` - new factory class

### 3. Configuration Format Changed

#### Old Configuration
```python
mcp_config = {
    'mcpServers': {
        'server-name': {
            'command': 'python',
            'args': ['path/to/server.py'],
            'env': {'API_KEY': 'key'}
        }
    }
}

tool = McpClientTool(
    available_tools=['search', 'fetch'],
    json_config=mcp_config
)
```

#### New Configuration
```python
# Via environment variables (recommended)
import os
os.environ['MCP_SERVER_URL'] = 'http://localhost:8001/mcp'
os.environ['MCP_TRANSPORT'] = 'streamable-http'
os.environ['MCP_API_KEY'] = 'your-api-key'

factory = McpToolsFactory()

# Or via parameters
factory = McpToolsFactory(
    url='http://localhost:8001/mcp',
    transport='streamable-http',
    headers={'Authorization': 'Bearer your-api-key'}
)
```

### 4. Usage Pattern Changed

#### Old Usage
```python
from mcp_client_tool import McpClientTool

mcp_tool = McpClientTool(
    available_tools=['search'],
    json_config=config
)

agent = Agent(
    tools=[mcp_tool],  # Single wrapper tool
    ...
)

# Agent had to call tool with tool_name parameter
# result = mcp_tool._run(tool_name='search', tool_args='{"query": "AI"}')
```

#### New Usage
```python
from mcp_client_tool import McpToolsFactory

with McpToolsFactory() as tools:
    agent = Agent(
        tools=tools,  # List of individual MCP tools
        ...
    )
    
    # Agent can call tools directly by name
    # Each MCP tool is a separate tool object
```

## Migration Steps

### Step 1: Update Dependencies

```bash
pip install --upgrade crewai-tools[mcp]>=0.12.0
```

### Step 2: Update Imports

```python
# Old
from mcp_client_tool import McpClientTool, McpClientToolSimple

# New
from mcp_client_tool import McpToolsFactory
```

### Step 3: Change Configuration

```python
# Old - complex JSON config with command/args
mcp_config = {
    'mcpServers': {
        'server': {
            'command': 'npx',
            'args': ['-y', '@modelcontextprotocol/server-brave-search'],
            'env': {'BRAVE_API_KEY': 'key'}
        }
    }
}

# New - simple URL-based config
import os
os.environ['MCP_SERVER_URL'] = 'http://localhost:8001/mcp'
os.environ['MCP_API_KEY'] = 'key'
```

### Step 4: Update Agent Code

```python
# Old
mcp_tool = McpClientTool(
    available_tools=['brave_web_search'],
    json_config=mcp_config
)

agent = Agent(
    role='Researcher',
    tools=[mcp_tool],
    ...
)

# New
with McpToolsFactory() as tools:
    agent = Agent(
        role='Researcher',
        tools=tools,  # All MCP tools directly
        ...
    )
```

### Step 5: Remove Tool Name Logic

The old approach required agents to know tool names and pass them as parameters. The new approach gives agents direct access to each tool.

```python
# Old - agent had to specify tool_name in parameters
# Tools showed as: tool_name, tool_args

# New - agent sees individual tools
# Tools show as: brave_web_search, read_file, etc.
```

## Benefits of New Approach

1. **Simpler Configuration**: URL-based instead of command/args
2. **Remote Servers**: Native HTTP/SSE support for remote MCP servers
3. **Better Integration**: Uses CrewAI's native MCP support
4. **Direct Tool Access**: Agents see individual tools, not a wrapper
5. **Maintained by CrewAI**: Less custom code, more reliable
6. **Environment Variables**: Standard configuration via env vars

## Example Migration

### Before (v0.1.0)

```python
from crewai import Agent, Task, Crew
from mcp_client_tool import McpClientTool

mcp_config = {
    'mcpServers': {
        'brave-search': {
            'command': 'npx',
            'args': ['-y', '@modelcontextprotocol/server-brave-search'],
            'env': {'BRAVE_API_KEY': 'your-key'}
        }
    }
}

mcp_tool = McpClientTool(
    available_tools=['brave_web_search'],
    json_config=mcp_config
)

agent = Agent(
    role='Researcher',
    tools=[mcp_tool],
    verbose=True
)

task = Task(
    description='Search for AI trends',
    agent=agent,
    expected_output='Research findings'
)

crew = Crew(agents=[agent], tasks=[task])
result = crew.kickoff()
```

### After (v0.2.0)

```python
import os
from crewai import Agent, Task, Crew
from mcp_client_tool import McpToolsFactory

# Set up environment
os.environ['MCP_SERVER_URL'] = 'http://localhost:8001/mcp'
os.environ['MCP_API_KEY'] = 'your-key'

with McpToolsFactory() as tools:
    agent = Agent(
        role='Researcher',
        tools=tools,
        verbose=True
    )
    
    task = Task(
        description='Search for AI trends',
        agent=agent,
        expected_output='Research findings'
    )
    
    crew = Crew(agents=[agent], tasks=[task])
    result = crew.kickoff()
```

## Troubleshooting Migration

### "Cannot find McpClientTool"
You're using the old class name. Update to `McpToolsFactory`.

### "MCP_SERVER_URL not set"
The new version requires a URL. Set the environment variable:
```bash
export MCP_SERVER_URL="http://your-server/mcp"
```

### "My MCP server uses stdio, not HTTP"
The new version primarily targets HTTP/SSE. For stdio servers:
1. Check if your server supports HTTP/SSE
2. Or set `MCP_TRANSPORT=stdio` (may have limited support)
3. Or run a local HTTP adapter for your stdio server

### "Tools not available"
Check what tools the server provides:
```python
with McpToolsFactory() as tools:
    print([tool.name for tool in tools])
```

## Getting Help

- Check the [README.md](README.md) for full documentation
- See [examples/](examples/) for working examples
- Read [QUICKSTART.md](QUICKSTART.md) for quick setup
- Open an issue on GitHub

---

**Note**: This is a major version change. The old API is completely removed. Please follow this guide carefully to migrate your code.

