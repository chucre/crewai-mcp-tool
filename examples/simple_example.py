"""
Minimal example using the MCP Tool

This example shows the simplest way to use the MCP Tool with CrewAI.
The tool connects to an MCP server and executes tools by name.

Usage:
    export MCP_SERVER_URL="http://localhost:8001/mcp"
    python simple_example.py
"""

from crewai import Agent, Task, Crew
from mcp_client_tool import McpTool


# Create the MCP tool (automatically reads from environment variables)
mcp_tool = McpTool()

# Create an agent with the MCP tool
agent = Agent(
    role='AI Assistant',
    goal='Help with tasks using MCP server tools',
    backstory='A helpful AI assistant with access to MCP tools.',
    tools=[mcp_tool],
    verbose=True
)

# Create a task
task = Task(
    description='Use the MCP tool to search for information about artificial intelligence.',
    agent=agent,
    expected_output='Research findings about AI'
)

# Run the crew
crew = Crew(agents=[agent], tasks=[task], verbose=True)
result = crew.kickoff()

print(f"\nResult: {result}")
