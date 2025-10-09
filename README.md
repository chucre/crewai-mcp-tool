# MCP Tools Factory for CrewAI

A lightweight factory class that connects CrewAI agents to MCP (Model Context Protocol) servers via HTTP/SSE transport. Built on top of CrewAI's native MCP support, this tool provides a simple interface for integrating remote MCP servers into your CrewAI workflows.

## Features

- 🌐 **HTTP/SSE Transport**: Connect to remote MCP servers over HTTP with streaming support
- 🔧 **Simple Factory Pattern**: Get tools with a single line of code
- 🔐 **Environment Variable Support**: Configure servers via environment variables
- 🎯 **Direct Tool Access**: Agents get individual MCP tools directly, not wrapped
- 🔌 **Multiple Transports**: Support for streamable-http, SSE, and stdio
- ⚡ **Context Manager Support**: Automatic connection lifecycle management
- 🛡️ **Built on CrewAI**: Leverages CrewAI's native MCPServerAdapter for reliability

## Installation

Ensure you have Python >=3.10 <3.14 installed on your system.

```bash
pip install -e .
# or
pip install crewai[tools]>=0.201.1 crewai-tools[mcp]>=0.12.0
```

## Quick Start

### 1. Set Up Environment Variables

```bash
export MCP_SERVER_URL="http://localhost:8001/mcp"
export MCP_TRANSPORT="streamable-http"  # Optional, this is the default
export MCP_API_KEY="your-api-key"       # Optional, for authenticated servers
```

### 2. Use with CrewAI

```python
from crewai import Agent, Task, Crew
from mcp_client_tool import McpToolsFactory

# Connect to MCP server and get tools
with McpToolsFactory() as tools:
    # Create agent with MCP tools
    agent = Agent(
        role='Research Assistant',
        goal='Research topics using MCP tools',
        backstory='An AI assistant with access to powerful research tools.',
        tools=tools,
        verbose=True
    )
    
    # Create and run task
    task = Task(
        description='Research the latest AI developments',
        agent=agent,
        expected_output='Comprehensive research summary'
    )
    
    crew = Crew(agents=[agent], tasks=[task])
    result = crew.kickoff()
```

## Usage

### Basic Usage (Recommended)

Use the context manager for automatic connection management:

```python
from mcp_client_tool import McpToolsFactory

with McpToolsFactory() as tools:
    # Tools are available here
    # Connection automatically managed
    print(f"Available tools: {[tool.name for tool in tools]}")
    
    # Use tools with your agents
    agent = Agent(tools=tools, ...)
```

### Manual Connection Management

For more control over the connection lifecycle:

```python
from mcp_client_tool import McpToolsFactory

factory = McpToolsFactory(
    url="http://localhost:8001/mcp",
    transport="streamable-http"
)

try:
    factory.start()
    tools = factory.get_tools()
    
    # Use tools with agents
    agent = Agent(tools=tools, ...)
    
finally:
    factory.stop()
```

### With Custom Configuration

```python
from mcp_client_tool import McpToolsFactory

factory = McpToolsFactory(
    url="https://your-mcp-server.com/api/mcp",
    transport="streamable-http",
    headers={
        "Authorization": "Bearer your-token",
        "X-Custom-Header": "value"
    }
)

with factory:
    tools = factory.get_tools()
    # Use tools...
```

## Configuration

### Environment Variables

The factory reads configuration from environment variables:

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `MCP_SERVER_URL` | Yes* | - | URL of your MCP server endpoint |
| `MCP_TRANSPORT` | No | `streamable-http` | Transport type |
| `MCP_API_KEY` | No | - | API key for authentication |

\* Required if not passed to `__init__()`

### Supported Transports

1. **streamable-http** (Default): HTTP-based transport with streaming support
   ```bash
   export MCP_TRANSPORT="streamable-http"
   export MCP_SERVER_URL="http://localhost:8001/mcp"
   ```

2. **sse**: Server-Sent Events transport
   ```bash
   export MCP_TRANSPORT="sse"
   export MCP_SERVER_URL="http://localhost:8001/sse"
   ```

3. **stdio**: Standard I/O for local processes
   ```bash
   export MCP_TRANSPORT="stdio"
   ```

### Using .env Files

Create a `.env` file in your project root:

```bash
# .env
MCP_SERVER_URL=http://localhost:8001/mcp
MCP_TRANSPORT=streamable-http
MCP_API_KEY=your-secret-key
```

Then load it in your code:

```python
from dotenv import load_dotenv
load_dotenv()

from mcp_client_tool import McpToolsFactory

# Environment variables are automatically read
with McpToolsFactory() as tools:
    # Use tools...
```

## Examples

### Example 1: Simple Research Agent

```python
from crewai import Agent, Task, Crew
from mcp_client_tool import McpToolsFactory

with McpToolsFactory() as tools:
    researcher = Agent(
        role='Researcher',
        goal='Find and analyze information',
        backstory='An expert researcher with access to powerful tools.',
        tools=tools,
        verbose=True
    )
    
    task = Task(
        description='Research quantum computing advancements',
        agent=researcher,
        expected_output='Comprehensive research report'
    )
    
    crew = Crew(agents=[researcher], tasks=[task])
    result = crew.kickoff()
```

### Example 2: Multiple Agents with Shared Tools

```python
from crewai import Agent, Task, Crew, Process
from mcp_client_tool import McpToolsFactory

with McpToolsFactory() as tools:
    researcher = Agent(
        role='Researcher',
        goal='Gather information',
        tools=tools,
        verbose=True
    )
    
    analyst = Agent(
        role='Analyst',
        goal='Analyze information',
        tools=tools,
        verbose=True
    )
    
    research_task = Task(
        description='Research AI trends',
        agent=researcher,
        expected_output='Research findings'
    )
    
    analysis_task = Task(
        description='Analyze the research findings',
        agent=analyst,
        expected_output='Analysis report',
        context=[research_task]
    )
    
    crew = Crew(
        agents=[researcher, analyst],
        tasks=[research_task, analysis_task],
        process=Process.sequential
    )
    
    result = crew.kickoff()
```

### Example 3: Manual Connection with Error Handling

```python
from mcp_client_tool import McpToolsFactory

factory = None
try:
    factory = McpToolsFactory()
    factory.start()
    
    print(f"Connected! Tools: {[t.name for t in factory.tools]}")
    
    # Use tools with agents
    agent = Agent(tools=factory.tools, ...)
    
except Exception as e:
    print(f"Error: {e}")
finally:
    if factory and factory.is_connected:
        factory.stop()
```

## API Reference

### McpToolsFactory

```python
class McpToolsFactory:
    def __init__(
        self,
        url: Optional[str] = None,
        transport: str = "streamable-http",
        headers: Optional[Dict[str, str]] = None
    )
```

**Methods:**
- `start()`: Initialize connection to MCP server
- `stop()`: Close connection and cleanup resources
- `get_tools()`: Get list of tools from the server
- `__enter__()`: Context manager entry (returns tools)
- `__exit__()`: Context manager exit (closes connection)

**Properties:**
- `tools`: List of available tools
- `is_connected`: Connection status (boolean)

**Parameters:**
- `url`: MCP server URL (or set `MCP_SERVER_URL` env var)
- `transport`: Transport type (default: "streamable-http")
- `headers`: Optional HTTP headers for authentication

## Common MCP Servers

Here are some popular MCP servers you can use:

### Brave Search
```bash
npx -y @modelcontextprotocol/server-brave-search
```

### Filesystem
```bash
npx -y @modelcontextprotocol/server-filesystem /path/to/directory
```

### GitHub
```bash
npx -y @modelcontextprotocol/server-github
```

For more MCP servers, see: https://github.com/modelcontextprotocol

## Troubleshooting

### Connection Errors

1. Verify server is running:
   ```bash
   curl http://localhost:8001/mcp
   ```

2. Check environment variables:
   ```bash
   echo $MCP_SERVER_URL
   echo $MCP_TRANSPORT
   ```

3. Try different transports if one doesn't work

### Authentication Issues

If your server requires authentication:

```python
factory = McpToolsFactory(
    url="https://your-server.com/mcp",
    headers={"Authorization": "Bearer your-token"}
)
```

Or set environment variable:
```bash
export MCP_API_KEY="your-token"
```

### Tool Discovery

Check what tools are available:

```python
with McpToolsFactory() as tools:
    for tool in tools:
        print(f"Tool: {tool.name}")
        print(f"Description: {tool.description}")
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For support and questions:

- [CrewAI Documentation](https://docs.crewai.com)
- [CrewAI MCP Integration](https://docs.crewai.com/en/mcp/streamable-http)
- [MCP Documentation](https://modelcontextprotocol.io)
- [GitHub Issues](https://github.com/joaomdmoura/crewai/issues)

## License

MIT License - feel free to use this tool in your projects!

---

Built with ❤️ using CrewAI and the Model Context Protocol
