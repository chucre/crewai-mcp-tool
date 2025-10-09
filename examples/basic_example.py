"""
Basic example of using the MCP Tool with CrewAI

This example demonstrates how to use the McpTool class, which is a CrewAI tool
that connects to a remote MCP server and executes tools dynamically.

Prerequisites:
1. Set MCP_SERVER_URL environment variable (e.g., export MCP_SERVER_URL="http://localhost:8001/mcp")
2. Ensure your MCP server is running and accessible
3. Install required packages: pip install -r requirements.txt
"""

import os
from crewai import Agent, Task, Crew
from mcp_client_tool import McpTool


def main():
    # Check if MCP_SERVER_URL is set
    if not os.environ.get('MCP_SERVER_URL'):
        print("Error: MCP_SERVER_URL environment variable is not set.")
        print("Please set it with: export MCP_SERVER_URL='http://your-mcp-server.com/mcp'")
        return

    print(f"Connecting to MCP server at: {os.environ.get('MCP_SERVER_URL')}")
    print(f"Using transport: {os.environ.get('MCP_TRANSPORT', 'streamable-http')}\n")

    try:
        # Create the MCP tool
        # It will automatically read configuration from environment variables
        mcp_tool = McpTool()
        
        print(f"✓ MCP Tool created successfully\n")

        # Create an agent with the MCP tool
        research_agent = Agent(
            role='Research Assistant',
            goal='Use MCP tools to gather and analyze information',
            backstory=(
                'You are an AI assistant specialized in research tasks. '
                'You have access to an MCP server with powerful tools. '
                'You execute tools by providing the tool name and arguments.'
            ),
            tools=[mcp_tool],
            verbose=True
        )

        # Define a task for the agent
        research_task = Task(
            description=(
                'Use the MCP tool to research the latest trends in artificial intelligence. '
                'First, determine what tools are available on the MCP server, then use '
                'appropriate tools to gather information. Provide a comprehensive summary '
                'with key insights and developments.'
            ),
            agent=research_agent,
            expected_output='A comprehensive summary of AI trends with key insights'
        )

        # Create and run the crew
        crew = Crew(
            agents=[research_agent],
            tasks=[research_task],
            verbose=True
        )

        # Execute the crew
        result = crew.kickoff()
        
        print('\n' + '='*50)
        print('RESULT:')
        print('='*50)
        print(result)

    except ValueError as e:
        print(f"Configuration error: {e}")
    except Exception as e:
        print(f"Error: {e}")
        print("\nTroubleshooting tips:")
        print("1. Ensure your MCP server is running")
        print("2. Check that MCP_SERVER_URL is correct")
        print("3. Verify network connectivity to the server")


if __name__ == '__main__':
    main()
