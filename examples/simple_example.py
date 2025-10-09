"""
Minimal example of using MCP Tools Factory

This is the simplest possible example showing how to connect to
an MCP server and use its tools with a CrewAI agent.

Usage:
    export MCP_SERVER_URL="http://localhost:8001/mcp"
    python simple_example.py
"""

from crewai import Agent, Task, Crew
from mcp_client_tool import McpToolsFactory


# Connect to MCP server and get tools (using context manager)
with McpToolsFactory() as tools:
    print(f"Available MCP tools: {[t.name for t in tools]}\n")
    
    # Create a simple agent with the tools
    agent = Agent(
        role='AI Assistant',
        goal='Help with tasks using MCP tools',
        backstory='A helpful AI assistant with access to MCP tools.',
        tools=tools,
        verbose=True
    )
    
    # Create a simple task
    task = Task(
        description='Use the available tools to help answer questions about AI.',
        agent=agent,
        expected_output='Helpful information about AI'
    )
    
    # Run the crew
    crew = Crew(agents=[agent], tasks=[task], verbose=True)
    result = crew.kickoff()
    
    print(f"\nResult: {result}")
