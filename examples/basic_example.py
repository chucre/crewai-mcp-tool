'''
Basic example of using the MCP Client Tool with CrewAI

This example demonstrates how to set up a simple CrewAI agent
that uses the MCP Client Tool to interact with an MCP server.
'''

from crewai import Agent, Task, Crew
from mcp_client_tool import McpClientTool


def main():
    # Define your MCP configuration
    # This example assumes you have an MCP server running
    mcp_config = {
        'mcpServers': {
            'example-server': {
                'command': 'python',
                'args': ['path/to/your/mcp_server.py'],
                # Optional: Add environment variables
                'env': {
                    'API_KEY': 'your-api-key-here'
                }
            }
        }
    }

    # List of tools available on your MCP server
    available_tools = [
        'search',
        'fetch',
        'analyze'
    ]

    # Initialize the MCP client tool
    mcp_tool = McpClientTool(
        available_tools=available_tools,
        json_config=mcp_config
    )

    # Create an agent with the MCP tool
    research_agent = Agent(
        role='Research Assistant',
        goal='Gather and analyze information using MCP tools',
        backstory=(
            'You are an AI assistant specialized in research tasks. '
            'You use MCP tools to search for information, fetch data, '
            'and analyze results to provide comprehensive answers.'
        ),
        tools=[mcp_tool],
        verbose=True
    )

    # Define a task for the agent
    research_task = Task(
        description=(
            'Research the latest trends in artificial intelligence. '
            'Use the MCP search tool to gather information, then analyze the results.'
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


if __name__ == '__main__':
    main()


