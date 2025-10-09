"""
Basic example of using the MCP Tools Factory with CrewAI

This example demonstrates how to connect to a remote MCP server
via HTTP/SSE and use its tools with CrewAI agents.

Prerequisites:
1. Set MCP_SERVER_URL environment variable (e.g., export MCP_SERVER_URL="http://localhost:8001/mcp")
2. Ensure your MCP server is running and accessible
3. Install required packages: pip install -r requirements.txt
"""

import os
from crewai import Agent, Task, Crew
from mcp_client_tool import McpToolsFactory


def main():
    # Check if MCP_SERVER_URL is set
    if not os.environ.get('MCP_SERVER_URL'):
        print("Error: MCP_SERVER_URL environment variable is not set.")
        print("Please set it with: export MCP_SERVER_URL='http://your-mcp-server.com/mcp'")
        return

    print(f"Connecting to MCP server at: {os.environ.get('MCP_SERVER_URL')}")
    print(f"Using transport: {os.environ.get('MCP_TRANSPORT', 'streamable-http')}\n")

    # Use context manager for automatic connection management
    try:
        with McpToolsFactory() as tools:
            print(f"Successfully connected! Available tools: {[tool.name for tool in tools]}\n")

            # Create an agent with the MCP tools
            research_agent = Agent(
                role='Research Assistant',
                goal='Use MCP tools to gather and analyze information',
                backstory=(
                    'You are an AI assistant specialized in research tasks. '
                    'You have access to powerful tools via MCP to search for information, '
                    'fetch data, and analyze results to provide comprehensive answers.'
                ),
                tools=tools,
                verbose=True
            )

            # Define a task for the agent
            research_task = Task(
                description=(
                    'Use the available MCP tools to research the latest trends '
                    'in artificial intelligence. Provide a comprehensive summary '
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
        print(f"Error connecting to MCP server: {e}")
        print("\nTroubleshooting tips:")
        print("1. Ensure your MCP server is running")
        print("2. Check that MCP_SERVER_URL is correct")
        print("3. Verify network connectivity to the server")


if __name__ == '__main__':
    main()
