"""
Comparison: McpTool vs McpToolsFactory

This example demonstrates the two different approaches for working with MCP servers:

1. McpTool: A single CrewAI tool that executes MCP tools by name
   - Best for: Publishing, simpler agent setup, when you want one tool to rule them all
   - Agent sees: One "MCP Tool" with tool_name and tool_arguments parameters

2. McpToolsFactory: A factory that returns individual MCP tools
   - Best for: Direct access to all MCP tools, when you want agents to see individual tools
   - Agent sees: Multiple individual tools (e.g., "search", "read_file", "analyze")
"""

import os
from crewai import Agent, Task, Crew
from mcp_client_tool import McpTool, McpToolsFactory


def approach_1_single_tool():
    """Approach 1: Using McpTool (single tool)"""
    print("\n" + "="*60)
    print("APPROACH 1: Using McpTool (Single Tool)")
    print("="*60)
    
    # Create one MCP tool that can execute any MCP server tool
    mcp_tool = McpTool()
    
    agent = Agent(
        role='Research Assistant',
        goal='Research topics using the MCP tool',
        backstory='An AI assistant that executes MCP tools by name.',
        tools=[mcp_tool],  # Single tool
        verbose=True
    )
    
    task = Task(
        description='Use the MCP tool to search for AI trends',
        agent=agent,
        expected_output='Research findings'
    )
    
    crew = Crew(agents=[agent], tasks=[task])
    result = crew.kickoff()
    
    print(f"\nResult: {result}")
    print("\n✓ Agent used one MCP Tool with tool_name parameter")


def approach_2_factory():
    """Approach 2: Using McpToolsFactory (multiple individual tools)"""
    print("\n" + "="*60)
    print("APPROACH 2: Using McpToolsFactory (Individual Tools)")
    print("="*60)
    
    # Get all individual tools from the MCP server
    with McpToolsFactory() as tools:
        print(f"Available tools: {[t.name for t in tools]}\n")
        
        agent = Agent(
            role='Research Assistant',
            goal='Research topics using available tools',
            backstory='An AI assistant with direct access to multiple tools.',
            tools=tools,  # Multiple individual tools
            verbose=True
        )
        
        task = Task(
            description='Search for AI trends using available tools',
            agent=agent,
            expected_output='Research findings'
        )
        
        crew = Crew(agents=[agent], tasks=[task])
        result = crew.kickoff()
        
        print(f"\nResult: {result}")
        print(f"\n✓ Agent used {len(tools)} individual tools directly")


def main():
    # Check configuration
    if not os.environ.get('MCP_SERVER_URL'):
        print("Error: MCP_SERVER_URL environment variable is not set.")
        print("Set it with: export MCP_SERVER_URL='http://your-mcp-server.com/mcp'")
        return
    
    print("="*60)
    print("MCP Tools Comparison Example")
    print("="*60)
    print(f"Server: {os.environ.get('MCP_SERVER_URL')}")
    print(f"Transport: {os.environ.get('MCP_TRANSPORT', 'streamable-http')}")
    
    try:
        # Uncomment the approach you want to try:
        
        # approach_1_single_tool()
        # approach_2_factory()
        
        # Or run both to see the difference:
        print("\n\nNote: Uncomment one of the approaches in main() to run the example")
        print("\nWhen to use each approach:")
        print("\n1. McpTool (Single Tool):")
        print("   - ✓ Better for publishing with 'crewai tool publish'")
        print("   - ✓ Simpler agent configuration (one tool)")
        print("   - ✓ Better when you want to control which tools agents can use")
        print("   - ✗ Agent needs to know tool names")
        
        print("\n2. McpToolsFactory (Individual Tools):")
        print("   - ✓ Agents see all tools directly by name")
        print("   - ✓ Better for complex workflows with multiple tools")
        print("   - ✓ Each tool has its own description and parameters")
        print("   - ✗ Cannot be published with 'crewai tool publish'")
        
    except Exception as e:
        print(f"Error: {e}")


if __name__ == '__main__':
    main()

