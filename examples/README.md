# MCP Client Tool Examples

This directory contains examples demonstrating how to use the MCP Client Tool with CrewAI.

## Examples

### 1. Basic Example (`basic_example.py`)

A simple example showing how to set up a CrewAI agent with the MCP Client Tool.

**Features:**
- Single agent setup
- Basic MCP configuration
- Simple task execution

**Run it:**
```bash
python examples/basic_example.py
```

### 2. Simple Example (`simple_example.py`)

Demonstrates the simplified version of the tool (`McpClientToolSimple`) that accepts string-based configuration.

**Features:**
- Direct tool execution
- String-based configuration
- No agent setup required

**Run it:**
```bash
python examples/simple_example.py
```

### 3. Advanced Example (`advanced_example.py`)

A more complex example with multiple agents working together using different MCP tools.

**Features:**
- Multiple agents (researcher and writer)
- Multiple MCP servers
- Sequential task execution
- Agent collaboration

**Run it:**
```bash
python examples/advanced_example.py
```

## MCP Configuration

The `mcp_config_example.json` file shows example configurations for various MCP servers:

- **Brave Search**: Web search using Brave Search API
- **Filesystem**: File system operations
- **GitHub**: GitHub API integration
- **Custom Python Server**: Example of a custom MCP server

## Before Running Examples

1. **Install dependencies:**
   ```bash
   cd /path/to/mcp_client_tool
   pip install -r requirements.txt
   ```

2. **Set up your MCP servers:**
   - Install Node.js if using NPX-based servers
   - Set up API keys as environment variables
   - Configure allowed directories for filesystem access

3. **Update configurations:**
   - Replace placeholder API keys with your actual keys
   - Update file paths to match your environment
   - Modify server commands as needed

## Common MCP Servers

Here are some popular MCP servers you can use:

### Official MCP Servers (via NPX)

```bash
# Brave Search
npx -y @modelcontextprotocol/server-brave-search

# Filesystem
npx -y @modelcontextprotocol/server-filesystem /path/to/dir

# GitHub
npx -y @modelcontextprotocol/server-github

# Google Maps
npx -y @modelcontextprotocol/server-google-maps

# Puppeteer (Browser automation)
npx -y @modelcontextprotocol/server-puppeteer
```

### Custom Python MCP Server

You can also create your own MCP server in Python. Here's a minimal example:

```python
# custom_mcp_server.py
from mcp.server import Server, Tool
from mcp.server.stdio import stdio_server

app = Server('custom-server')

@app.list_tools()
async def list_tools():
    return [
        Tool(
            name='hello',
            description='Says hello',
            inputSchema={
                'type': 'object',
                'properties': {
                    'name': {'type': 'string'}
                }
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict):
    if name == 'hello':
        return f'Hello, {arguments.get("name", "World")}!'

if __name__ == '__main__':
    stdio_server(app)
```

Then use it in your configuration:

```json
{
  "mcpServers": {
    "custom": {
      "command": "python",
      "args": ["custom_mcp_server.py"]
    }
  }
}
```

## Troubleshooting

### Issue: MCP package not found

**Solution:**
```bash
pip install mcp
```

### Issue: NPX command not found

**Solution:**
Install Node.js from [nodejs.org](https://nodejs.org)

### Issue: Server connection timeout

**Solutions:**
- Check if the server command is correct
- Verify API keys are set
- Check server logs for errors
- Ensure required dependencies are installed

### Issue: Tool not found

**Solutions:**
- Verify the tool name matches exactly
- Check if the server is providing the tool
- List available tools by calling `session.list_tools()`

## Environment Variables

Set these environment variables before running examples:

```bash
# For Brave Search
export BRAVE_API_KEY='your-brave-api-key'

# For GitHub
export GITHUB_TOKEN='your-github-token'

# For OpenAI (used by CrewAI)
export OPENAI_API_KEY='your-openai-api-key'
```

Or create a `.env` file:

```bash
BRAVE_API_KEY=your-brave-api-key
GITHUB_TOKEN=your-github-token
OPENAI_API_KEY=your-openai-api-key
```

## Next Steps

1. Start with `basic_example.py` to understand the fundamentals
2. Try `simple_example.py` for direct tool usage
3. Explore `advanced_example.py` for multi-agent scenarios
4. Create your own custom MCP server
5. Integrate with your existing CrewAI projects

## Resources

- [CrewAI Documentation](https://docs.crewai.com)
- [MCP Documentation](https://modelcontextprotocol.io)
- [MCP Servers List](https://github.com/modelcontextprotocol/servers)

Happy coding! 🚀


