# Quick Start Guide

Get up and running with MCP Tools Factory in under 5 minutes!

## Step 1: Install

```bash
pip install crewai[tools]>=0.201.1 crewai-tools[mcp]>=0.12.0
```

Or if you have this repository:

```bash
cd /path/to/crewai-mcp-tool
pip install -e .
```

## Step 2: Start an MCP Server

You need an MCP server running. Here are some quick options:

### Option A: Brave Search (requires API key)

```bash
export BRAVE_API_KEY="your-brave-api-key"
npx -y @modelcontextprotocol/server-brave-search
```

### Option B: Filesystem

```bash
npx -y @modelcontextprotocol/server-filesystem /tmp
```

### Option C: Your Own Server

If you have your own MCP server, start it and note its URL.

## Step 3: Set Environment Variables

```bash
export MCP_SERVER_URL="http://localhost:8001/mcp"
export MCP_TRANSPORT="streamable-http"  # Optional, this is default
```

## Step 4: Run Your First Agent

Create a file `my_first_mcp_agent.py`:

```python
from crewai import Agent, Task, Crew
from mcp_client_tool import McpToolsFactory

# Connect to MCP server and get tools
with McpToolsFactory() as tools:
    print(f"Connected! Available tools: {[tool.name for tool in tools]}\n")
    
    # Create an agent with MCP tools
    agent = Agent(
        role='Research Assistant',
        goal='Help with research using MCP tools',
        backstory='A helpful AI with access to powerful tools.',
        tools=tools,
        verbose=True
    )
    
    # Create a task
    task = Task(
        description='Search for information about artificial intelligence',
        agent=agent,
        expected_output='Research findings about AI'
    )
    
    # Run it!
    crew = Crew(agents=[agent], tasks=[task])
    result = crew.kickoff()
    
    print(f"\n{'='*50}")
    print(f"Result: {result}")
    print(f"{'='*50}")
```

Run it:

```bash
python my_first_mcp_agent.py
```

## Step 5: Explore Examples

Check out more examples in the `examples/` directory:

```bash
# Simple example
python examples/simple_example.py

# With error handling
python examples/basic_example.py

# Multiple agents working together
python examples/advanced_example.py
```

## Common Patterns

### Pattern 1: Environment Variables

Create a `.env` file:

```bash
MCP_SERVER_URL=http://localhost:8001/mcp
MCP_TRANSPORT=streamable-http
MCP_API_KEY=your-secret-key
```

Load it in your code:

```python
from dotenv import load_dotenv
load_dotenv()

from mcp_client_tool import McpToolsFactory

with McpToolsFactory() as tools:
    # Environment variables automatically loaded
    pass
```

### Pattern 2: Context Manager (Recommended)

```python
with McpToolsFactory() as tools:
    # Connection automatically managed
    agent = Agent(tools=tools, ...)
    # Connection automatically closed when done
```

### Pattern 3: Manual Connection

```python
factory = McpToolsFactory()
try:
    factory.start()
    tools = factory.get_tools()
    agent = Agent(tools=tools, ...)
finally:
    factory.stop()
```

### Pattern 4: Custom Headers

```python
factory = McpToolsFactory(
    url="https://api.example.com/mcp",
    headers={
        "Authorization": "Bearer your-token",
        "X-Custom-Header": "value"
    }
)
```

## Troubleshooting

### "MCP_SERVER_URL environment variable is not set"

Set the environment variable:
```bash
export MCP_SERVER_URL="http://localhost:8001/mcp"
```

### "Failed to connect to MCP server"

1. Check if the server is running
2. Verify the URL is correct
3. Test with curl:
   ```bash
   curl http://localhost:8001/mcp
   ```

### "No module named 'crewai_tools'"

Install the MCP support:
```bash
pip install 'crewai-tools[mcp]>=0.12.0'
```

### Server doesn't have the tools I expected

Check what tools are available:
```python
with McpToolsFactory() as tools:
    for tool in tools:
        print(f"- {tool.name}: {tool.description}")
```

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check out [examples/README.md](examples/README.md) for more examples
- Learn about MCP at [modelcontextprotocol.io](https://modelcontextprotocol.io)
- Read CrewAI's MCP docs at [docs.crewai.com](https://docs.crewai.com/en/mcp/streamable-http)

## Need Help?

- Check the [Troubleshooting](#troubleshooting) section above
- Read the [examples/README.md](examples/README.md)
- Open an issue on GitHub
- Check CrewAI documentation

Happy building! 🚀
