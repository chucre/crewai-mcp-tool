# MCP Tools Factory Examples

This directory contains examples demonstrating how to use the MCP Tools Factory with CrewAI.

## Prerequisites

Before running these examples, you need:

1. **Install dependencies:**
   ```bash
   pip install -r ../requirements.txt
   ```

2. **Set up environment variables:**
   ```bash
   export MCP_SERVER_URL="http://your-mcp-server.com/mcp"
   # Optional:
   export MCP_TRANSPORT="streamable-http"  # Default transport
   export MCP_API_KEY="your-api-key"       # If authentication is required
   ```

3. **Have an MCP server running:**
   - You can use any MCP-compliant server
   - See the MCP documentation for setting up servers: https://modelcontextprotocol.io/

## Examples

### 1. simple_example.py

The most minimal example showing the basic usage pattern.

```bash
python simple_example.py
```

**What it demonstrates:**
- Context manager usage (recommended)
- Connecting to an MCP server
- Using tools with a single agent

### 2. basic_example.py

A straightforward example with proper error handling and explanations.

```bash
python basic_example.py
```

**What it demonstrates:**
- Environment variable configuration
- Connection error handling
- Creating agents with MCP tools
- Running simple tasks

### 3. advanced_example.py

A comprehensive example with multiple agents and complex workflows.

```bash
python advanced_example.py
```

**What it demonstrates:**
- Manual connection management
- Multiple agents working together
- Sequential task execution with dependencies
- Proper cleanup with try/finally blocks
- Different agents using the same tools for different purposes

## Configuration

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `MCP_SERVER_URL` | Yes | - | URL of your MCP server endpoint |
| `MCP_TRANSPORT` | No | `streamable-http` | Transport type (`streamable-http`, `sse`, or `stdio`) |
| `MCP_API_KEY` | No | - | API key for authentication (adds Authorization header) |

### Using .env Files

You can create a `.env` file in your project root:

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

## Supported Transports

### 1. Streamable HTTP (Default)
```bash
export MCP_TRANSPORT="streamable-http"
export MCP_SERVER_URL="http://localhost:8001/mcp"
```

Best for remote MCP servers with HTTP endpoints that support streaming.

### 2. Server-Sent Events (SSE)
```bash
export MCP_TRANSPORT="sse"
export MCP_SERVER_URL="http://localhost:8001/sse"
```

For servers that use SSE for server-to-client communication.

### 3. Standard I/O (stdio)
```bash
export MCP_TRANSPORT="stdio"
```

For local MCP servers running as separate processes. Note: stdio transport may require different configuration in CrewAI's MCPServerAdapter.

## Common MCP Servers

Here are some popular MCP servers you can connect to:

### Brave Search
```bash
# Run the Brave Search MCP server
npx -y @modelcontextprotocol/server-brave-search
```

Set environment:
```bash
export MCP_SERVER_URL="http://localhost:8001/mcp"
export BRAVE_API_KEY="your-brave-api-key"
```

### Filesystem
```bash
# Run the Filesystem MCP server
npx -y @modelcontextprotocol/server-filesystem /path/to/allowed/directory
```

### GitHub
```bash
# Run the GitHub MCP server
npx -y @modelcontextprotocol/server-github
```

Set environment:
```bash
export GITHUB_TOKEN="your-github-token"
```

## Troubleshooting

### Connection Errors

If you get connection errors:

1. **Verify the server is running:**
   ```bash
   curl http://localhost:8001/mcp
   ```

2. **Check the URL:**
   - Ensure `MCP_SERVER_URL` includes the correct protocol (http/https)
   - Verify the port number is correct
   - Check if there's a path component (e.g., `/mcp` or `/sse`)

3. **Check transport compatibility:**
   - Ensure your server supports the transport you're using
   - Try different transports if one doesn't work

### Authentication Errors

If you need authentication:

1. Set `MCP_API_KEY` environment variable
2. Or pass custom headers:
   ```python
   factory = McpToolsFactory(
       url="http://your-server.com/mcp",
       headers={"Authorization": "Bearer your-token"}
   )
   ```

### Tool Not Found Errors

If tools aren't available:

1. Check what tools the server provides:
   ```python
   with McpToolsFactory() as tools:
       print([tool.name for tool in tools])
   ```

2. Verify the server is configured correctly
3. Check server logs for any errors

## Additional Resources

- [CrewAI Documentation](https://docs.crewai.com/)
- [MCP Documentation](https://modelcontextprotocol.io/)
- [CrewAI MCP Integration Guide](https://docs.crewai.com/en/mcp/streamable-http)

## Need Help?

If you run into issues:

1. Check the troubleshooting section above
2. Review the MCP server documentation
3. Check CrewAI's MCP integration docs
4. Open an issue in the repository
