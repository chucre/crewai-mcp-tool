# MCP Tools for CrewAI

Connect CrewAI agents to MCP (Model Context Protocol) servers via HTTP/SSE transport. Built on top of CrewAI's native MCP support, this package provides tools for integrating remote MCP servers into your CrewAI workflows.

## Features

- 🌐 **HTTP/SSE Transport**: Connect to remote MCP servers over HTTP with streaming support
- 🔧 **Two Usage Patterns**: Single tool or multiple individual tools
- 🔐 **Environment Variable Support**: Configure servers via environment variables
- 🔌 **Multiple Transports**: Support for streamable-http, SSE, and stdio
- ⚡ **Simple Integration**: Works seamlessly with CrewAI agents
- 🛡️ **Built on CrewAI**: Leverages CrewAI's native MCPServerAdapter for reliability
- 📦 **Publishable**: McpTool can be published via `crewai tool publish`

## Installation

Ensure you have Python >=3.10 <3.14 installed on your system.

```bash
pip install -e .
# or
pip install crewai[tools]>=0.201.1 crewai-tools[mcp]>=0.12.0
```

## Two Ways to Use MCP Tools

### Option 1: McpTool (Single Tool - Recommended for Publishing)

Use `McpTool` when you want a single CrewAI tool that can execute any MCP server tool by name.

**Best for:**
- Publishing with `crewai tool publish`
- Simpler agent configuration
- Controlled access to MCP tools

**Quick Start:**

```python
from crewai import Agent, Task, Crew
from mcp_client_tool import McpTool

# Create the MCP tool
mcp_tool = McpTool()  # Reads from MCP_SERVER_URL env var

# Create agent with the tool
agent = Agent(
    role='Research Assistant',
    goal='Research topics using MCP tools',
    backstory='An AI assistant with access to MCP server tools.',
    tools=[mcp_tool],
    verbose=True
)

# The agent will use tool_name and tool_arguments to execute MCP tools
task = Task(
    description='Use the MCP tool to search for AI trends',
    agent=agent,
    expected_output='Research findings'
)

crew = Crew(agents=[agent], tasks=[task])
result = crew.kickoff()
```

### Option 2: McpToolsFactory (Multiple Individual Tools)

Use `McpToolsFactory` when you want agents to have direct access to all individual MCP tools.

**Best for:**
- Direct access to all MCP tools
- Complex workflows with multiple tools
- When each tool needs its own description

**Quick Start:**

```python
from crewai import Agent, Task, Crew
from mcp_client_tool import McpToolsFactory

# Connect to MCP server and get all tools
with McpToolsFactory() as tools:
    print(f"Available tools: {[t.name for t in tools]}")
    
    # Create agent with all individual tools
    agent = Agent(
        role='Research Assistant',
        goal='Research topics using available tools',
        backstory='An AI assistant with access to multiple research tools.',
        tools=tools,  # List of individual tools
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

## Configuration

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `MCP_SERVER_URL` | Yes* | - | URL of your MCP server endpoint |
| `MCP_TRANSPORT` | No | `streamable-http` | Transport type |
| `MCP_API_KEY` | No | - | API key for authentication |

\* Required if not passed to constructor

### Setup

```bash
export MCP_SERVER_URL="http://localhost:8001/mcp"
export MCP_TRANSPORT="streamable-http"
export MCP_API_KEY="your-api-key"
```

Or use a `.env` file:

```bash
# .env
MCP_SERVER_URL=http://localhost:8001/mcp
MCP_TRANSPORT=streamable-http
MCP_API_KEY=your-secret-key
```

Then load it:

```python
from dotenv import load_dotenv
load_dotenv()
```

### Supported Transports

1. **streamable-http** (Default): HTTP-based transport with streaming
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

## Examples

### Example 1: Simple Single Tool

```python
from crewai import Agent, Crew, Task
from mcp_client_tool import McpTool

# Create the MCP tool (reads config from environment)
mcp_tool = McpTool()

agent = Agent(
    role='Assistant',
    goal='Help with tasks',
    tools=[mcp_tool],
    verbose=True
)

task = Task(description='Search for information', agent=agent, expected_output='Results')
crew = Crew(agents=[agent], tasks=[task])
result = crew.kickoff()
```

### Example 2: Factory with Multiple Tools

```python
from crewai import Agent, Crew, Task
from mcp_client_tool import McpToolsFactory

with McpToolsFactory() as tools:
    agent = Agent(
        role='Assistant',
        goal='Help with tasks',
        tools=tools,  # Multiple individual tools
        verbose=True
    )
    
    task = Task(description='Research AI', agent=agent, expected_output='Report')
    crew = Crew(agents=[agent], tasks=[task])
    result = crew.kickoff()
```

### Example 3: Custom Configuration

```python
from mcp_client_tool import McpTool

# Option 1: Single tool with custom config
mcp_tool = McpTool(
    url="https://api.example.com/mcp",
    transport="streamable-http",
    headers={"Authorization": "Bearer token"}
)

# Option 2: Factory with custom config
from mcp_client_tool import McpToolsFactory

factory = McpToolsFactory(
    url="https://api.example.com/mcp",
    transport="streamable-http",
    headers={"Authorization": "Bearer token"}
)
factory.start()
tools = factory.get_tools()
# ... use tools ...
factory.stop()
```

### Example 4: Multiple Agents with Different Access

```python
from crewai import Agent, Task, Crew, Process
from mcp_client_tool import McpTool

# Create MCP tool
mcp_tool = McpTool()

# Researcher uses MCP tools
researcher = Agent(
    role='Researcher',
    goal='Gather information',
    tools=[mcp_tool],
    verbose=True
)

# Analyst doesn't need MCP tools
analyst = Agent(
    role='Analyst',
    goal='Analyze information',
    tools=[],  # No MCP access
    verbose=True
)

research_task = Task(
    description='Research quantum computing',
    agent=researcher,
    expected_output='Research findings'
)

analysis_task = Task(
    description='Analyze the research',
    agent=analyst,
    expected_output='Analysis',
    context=[research_task]
)

crew = Crew(
    agents=[researcher, analyst],
    tasks=[research_task, analysis_task],
    process=Process.sequential
)

result = crew.kickoff()
```

## API Reference

### McpTool

```python
class McpTool(BaseTool):
    """A CrewAI tool that executes MCP tools dynamically."""
    
    def __init__(
        self,
        url: Optional[str] = None,
        transport: str = "streamable-http",
        headers: Optional[Dict[str, str]] = None
    )
```

**Parameters:**
- `url`: MCP server URL (or set `MCP_SERVER_URL` env var)
- `transport`: Transport type (default: "streamable-http")
- `headers`: Optional HTTP headers for authentication

**Tool Parameters (visible to agents):**
- `tool_name`: Name of the MCP tool to execute
- `tool_arguments`: Dictionary of arguments to pass to the tool

### McpToolsFactory

```python
class McpToolsFactory:
    """Factory that returns individual MCP tools."""
    
    def __init__(
        self,
        url: Optional[str] = None,
        transport: str = "streamable-http",
        headers: Optional[Dict[str, str]] = None
    )
```

**Methods:**
- `start()`: Initialize connection
- `stop()`: Close connection
- `get_tools()`: Get list of tools
- `__enter__()`: Context manager entry
- `__exit__()`: Context manager exit

**Properties:**
- `tools`: List of available tools
- `is_connected`: Connection status

## Publishing

To publish `McpTool` to the CrewAI tool marketplace:

```bash
# Make sure you're in a virtual environment with dependencies installed
source .venv/bin/activate  # or your venv path

# Publish the tool
.venv/bin/crewai tool publish
```

**Note:** Only `McpTool` can be published. `McpToolsFactory` is a helper class, not a publishable tool.

## Common MCP Servers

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

For more MCP servers: https://github.com/modelcontextprotocol

## Troubleshooting

### Connection Errors

1. Verify server is running:
   ```bash
   curl http://localhost:8001/mcp
   ```

2. Check environment variables:
   ```bash
   echo $MCP_SERVER_URL
   ```

3. Try different transports

### Tool Not Found

Check available tools:

```python
# With McpTool
mcp_tool = McpTool()
# The tool will show available tools in error messages

# With McpToolsFactory
with McpToolsFactory() as tools:
    for tool in tools:
        print(f"- {tool.name}: {tool.description}")
```

### Authentication Issues

Set API key:

```bash
export MCP_API_KEY="your-token"
```

Or pass headers:

```python
tool = McpTool(headers={"Authorization": "Bearer token"})
```

## Which Approach Should I Use?

| Feature | McpTool | McpToolsFactory |
|---------|---------|-----------------|
| Publishable via `crewai tool publish` | ✅ Yes | ❌ No |
| Agent sees individual tools | ❌ No (one tool) | ✅ Yes |
| Simpler agent setup | ✅ Yes | ❌ No |
| Control tool access per agent | ✅ Easy | ⚠️ Harder |
| Agent needs to know tool names | ✅ Yes | ❌ No |
| Best for production | ✅ Yes | ⚠️ Depends |

**Recommendation:** Use `McpTool` for most cases, especially if you want to publish your tool.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

- [CrewAI Documentation](https://docs.crewai.com)
- [CrewAI MCP Integration](https://docs.crewai.com/en/mcp/streamable-http)
- [MCP Documentation](https://modelcontextprotocol.io)

## License

MIT License - feel free to use this tool in your projects!

---

Built with ❤️ using CrewAI and the Model Context Protocol
