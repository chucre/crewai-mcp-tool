# MCP Client Tool for CrewAI

A CrewAI tool that acts as an MCP (Model Context Protocol) client, enabling your agents to interact with MCP-compliant servers and execute tools through the MCP protocol.

## Features

- 🔌 Connect to MCP servers using stdio protocol
- 🛠️ Execute MCP tools dynamically based on configuration
- 📋 Support for multiple MCP servers
- 🎯 Two variants: full-featured and simplified
- ⚙️ JSON-based configuration (mcp.json style)

## Installing

Ensure you have Python >=3.10 <3.14 installed on your system. This project
uses [UV](https://docs.astral.sh/uv/) for dependency management and package
handling, offering a seamless setup and execution experience.

First, if you haven't already, install `uv`:

```bash
pip install uv
```

Next, navigate to your project directory and install the dependencies with:

```bash
crewai install
```

## Usage

### Basic Usage

```python
from crewai import Agent, Task, Crew
from mcp_client_tool import McpClientTool

# Define your MCP configuration
mcp_config = {
    'mcpServers': {
        'example-server': {
            'command': 'python',
            'args': ['path/to/mcp_server.py'],
            'env': {
                'API_KEY': 'your-api-key'
            }
        }
    }
}

# Initialize the MCP client tool
mcp_tool = McpClientTool(
    available_tools=['search', 'fetch', 'analyze'],
    json_config=mcp_config
)

# Create an agent with the MCP tool
agent = Agent(
    role='Research Assistant',
    goal='Gather and analyze information',
    backstory='An AI assistant specialized in research tasks',
    tools=[mcp_tool],
    verbose=True
)

# Define a task
task = Task(
    description='Use the MCP tool to search for information about AI',
    agent=agent,
    expected_output='Research findings'
)

# Create and run the crew
crew = Crew(agents=[agent], tasks=[task])
result = crew.kickoff()
```

### Using the Simplified Version

For simpler use cases, you can use the `McpClientToolSimple` class:

```python
from mcp_client_tool import McpClientToolSimple

# Initialize the simplified tool
simple_tool = McpClientToolSimple()

# Use it directly
result = simple_tool._run(
    available_tools='search,fetch,analyze',
    json_config='{"mcpServers": {"server": {"command": "python", "args": ["server.py"]}}}',
    tool_name='search',
    tool_args='{"query": "AI trends"}'
)
```

## Configuration

### MCP Configuration Format (mcp.json)

The tool expects a configuration in the following format:

```json
{
  "mcpServers": {
    "server-name": {
      "command": "python",
      "args": ["path/to/server.py"],
      "env": {
        "VARIABLE_NAME": "value"
      }
    },
    "another-server": {
      "command": "node",
      "args": ["path/to/server.js"]
    }
  }
}
```

### Configuration Fields

- **mcpServers**: Object containing server configurations
  - **server-name**: Unique identifier for the server
    - **command**: Command to start the MCP server
    - **args**: Array of arguments to pass to the command
    - **env** (optional): Environment variables to set

### Available Tools List

The `available_tools` parameter should be a list of tool names that the MCP server provides. Example:

```python
available_tools = [
    'search',
    'fetch_url',
    'analyze_data',
    'generate_report'
]
```

## Tool Execution

To execute an MCP tool through a CrewAI agent:

```python
# The agent will use the tool with parameters
result = mcp_tool._run(
    tool_name='search',
    tool_args={
        'query': 'machine learning',
        'limit': 10
    }
)
```

## Examples

### Example 1: Web Search Tool

```python
mcp_config = {
    'mcpServers': {
        'web-search': {
            'command': 'npx',
            'args': ['-y', '@modelcontextprotocol/server-brave-search']
        }
    }
}

mcp_tool = McpClientTool(
    available_tools=['brave_web_search'],
    json_config=mcp_config
)
```

### Example 2: File System Tool

```python
mcp_config = {
    'mcpServers': {
        'filesystem': {
            'command': 'npx',
            'args': ['-y', '@modelcontextprotocol/server-filesystem', '/path/to/allowed/dir']
        }
    }
}

mcp_tool = McpClientTool(
    available_tools=['read_file', 'write_file', 'list_directory'],
    json_config=mcp_config
)
```

### Example 3: Multiple Servers

```python
mcp_config = {
    'mcpServers': {
        'web-search': {
            'command': 'npx',
            'args': ['-y', '@modelcontextprotocol/server-brave-search']
        },
        'github': {
            'command': 'npx',
            'args': ['-y', '@modelcontextprotocol/server-github'],
            'env': {
                'GITHUB_TOKEN': 'your-github-token'
            }
        }
    }
}

mcp_tool = McpClientTool(
    available_tools=['brave_web_search', 'github_search_repositories'],
    json_config=mcp_config
)
```

## Development

### Installing for Development

```bash
# Clone the repository
git clone <repo-url>
cd mcp_client_tool

# Install dependencies
pip install uv
crewai install

# Install in development mode
pip install -e .
```

### Running Tests

```bash
# Run tests (if available)
pytest tests/
```

## Publishing

Collaborate by sharing tools within your organization, or publish them publicly
to contribute with the community.

```bash
crewai tool publish mcp_client_tool
```

Others may install your tool in their crews running:

```bash
crewai tool install mcp_client_tool
```

## Troubleshooting

### Common Issues

1. **MCP package not installed**
   ```bash
   pip install mcp
   ```

2. **Server command not found**
   - Ensure the server command is in your PATH
   - Use absolute paths for custom server scripts

3. **Connection timeout**
   - Check if the server is starting correctly
   - Verify the command and arguments are correct
   - Check server logs for errors

## How to Deploy to Dev Environment

To deploy this project to your development environment:

1. **Clone and Install:**
   ```bash
   cd /path/to/your/crewai/project
   pip install -e /path/to/mcp_client_tool
   ```

2. **Or install from repository:**
   ```bash
   pip install git+<repo-url>
   ```

3. **Import and use in your crew:**
   ```python
   from mcp_client_tool import McpClientTool
   ```

## Support

For support, questions, or feedback regarding the MCP Client Tool or CrewAI:

- Visit our [documentation](https://docs.crewai.com)
- Reach out to us through our [GitHub repository](https://github.com/joaomdmoura/crewai)
- [Join our Discord](https://discord.com/invite/X4JWnZnxPb)
- [MCP Documentation](https://modelcontextprotocol.io)

## License

MIT License - feel free to use this tool in your projects!

---

Let's create wonders together with the power and simplicity of CrewAI and MCP! 🚀
