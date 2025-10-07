# MCP Client Tool - Quick Start Guide

Get started with the MCP Client Tool in 5 minutes!

## Step 1: Install the Tool

```bash
# Navigate to the project directory
cd /Users/fernandocommons/code/crewcode/mcp_client_tool

# Run the deployment script
chmod +x deploy_dev.sh
./deploy_dev.sh
```

Or manually:

```bash
# Install dependencies
pip install -r requirements.txt

# Install the tool in editable mode
pip install -e .
```

## Step 2: Set Up Environment Variables

```bash
# Copy the example env file
cp .env.example .env

# Edit .env and add your API keys
# At minimum, you need OPENAI_API_KEY for CrewAI
```

## Step 3: Choose Your MCP Server

### Option A: Use NPX-based MCP Servers (Easiest)

Install Node.js if you haven't already: https://nodejs.org

**Popular MCP Servers:**

```bash
# Brave Search
npx -y @modelcontextprotocol/server-brave-search

# Filesystem
npx -y @modelcontextprotocol/server-filesystem /path/to/dir

# GitHub
npx -y @modelcontextprotocol/server-github
```

### Option B: Create Your Own Python MCP Server

See `examples/README.md` for a simple Python MCP server example.

## Step 4: Create Your First CrewAI Agent with MCP

Create a file `my_first_mcp_agent.py`:

```python
from crewai import Agent, Task, Crew
from mcp_client_tool import McpClientTool

# Configure MCP
mcp_config = {
    'mcpServers': {
        'filesystem': {
            'command': 'npx',
            'args': ['-y', '@modelcontextprotocol/server-filesystem', '/tmp']
        }
    }
}

# Create the tool
mcp_tool = McpClientTool(
    available_tools=['read_file', 'write_file', 'list_directory'],
    json_config=mcp_config
)

# Create an agent
agent = Agent(
    role='File Manager',
    goal='Manage files and directories',
    backstory='An assistant that helps with file operations',
    tools=[mcp_tool],
    verbose=True
)

# Create a task
task = Task(
    description='List all files in /tmp directory',
    agent=agent,
    expected_output='A list of files in the /tmp directory'
)

# Run the crew
crew = Crew(agents=[agent], tasks=[task], verbose=True)
result = crew.kickoff()

print(result)
```

## Step 5: Run Your Agent

```bash
python my_first_mcp_agent.py
```

## What's Next?

1. **Explore Examples:**
   - `examples/basic_example.py` - Simple single-agent setup
   - `examples/advanced_example.py` - Multi-agent collaboration
   - `examples/simple_example.py` - Direct tool usage

2. **Try Different MCP Servers:**
   - Brave Search for web searching
   - GitHub for repository operations
   - Google Maps for location services
   - Create your own custom server

3. **Read the Full Documentation:**
   - See `README.md` for comprehensive documentation
   - Check `examples/README.md` for more examples

## Common Issues

### Issue: "Module not found"
```bash
# Make sure you installed the package
pip install -e .
```

### Issue: "NPX command not found"
```bash
# Install Node.js from https://nodejs.org
# Then try the npx commands again
```

### Issue: "MCP package not installed"
```bash
pip install mcp
```

### Issue: "OpenAI API key not found"
```bash
# Add to .env file:
echo "OPENAI_API_KEY=your-key-here" >> .env
```

## Architecture Overview

```
┌─────────────────┐
│  CrewAI Agent   │
└────────┬────────┘
         │
         │ uses
         ▼
┌─────────────────┐
│ MCP Client Tool │
└────────┬────────┘
         │
         │ connects to
         ▼
┌─────────────────┐
│   MCP Server    │ (Brave Search, GitHub, etc.)
└────────┬────────┘
         │
         │ provides
         ▼
┌─────────────────┐
│  External APIs  │ (Search, Files, etc.)
└─────────────────┘
```

## Key Concepts

### 1. MCP Configuration (mcp.json style)

```json
{
  "mcpServers": {
    "server-name": {
      "command": "command-to-run",
      "args": ["arg1", "arg2"],
      "env": {
        "ENV_VAR": "value"
      }
    }
  }
}
```

### 2. Available Tools List

List of tool names that the MCP server provides:

```python
available_tools = ['search', 'fetch', 'analyze']
```

### 3. Tool Execution

The agent automatically calls the MCP tool when needed, or you can call it directly:

```python
result = mcp_tool._run(
    tool_name='search',
    tool_args={'query': 'AI trends'}
)
```

## Tips & Best Practices

1. **Start Simple:** Begin with one MCP server and one agent
2. **Test Servers:** Verify MCP servers work standalone before integrating
3. **Use Environment Variables:** Keep API keys in `.env` file
4. **Check Logs:** Use `verbose=True` for debugging
5. **Read Examples:** The examples/ directory has complete working code

## Support & Resources

- 📖 [Full README](README.md)
- 💡 [Examples Directory](examples/)
- 🔗 [CrewAI Docs](https://docs.crewai.com)
- 🔗 [MCP Documentation](https://modelcontextprotocol.io)

## Ready to Build?

You're all set! Start building amazing AI agents with MCP capabilities. 🚀

For more advanced use cases, check out the `examples/` directory and the full README.md.


