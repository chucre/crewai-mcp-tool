"""
Advanced example with multiple agents using MCP tools

This example demonstrates:
- Multiple agents working together
- Agents using different subsets of MCP tools
- Sequential task execution with dependencies
- Manual connection management for more control

Prerequisites:
1. Set MCP_SERVER_URL environment variable
2. Optionally set MCP_API_KEY for authenticated servers
3. Ensure your MCP server is running and accessible
"""

import os
from crewai import Agent, Task, Crew, Process
from mcp_client_tool import McpToolsFactory


def main():
    # Check configuration
    mcp_url = os.environ.get('MCP_SERVER_URL')
    if not mcp_url:
        print("Error: MCP_SERVER_URL environment variable is not set.")
        print("Set it with: export MCP_SERVER_URL='http://your-mcp-server.com/mcp'")
        return

    print(f"Connecting to MCP server at: {mcp_url}")
    print(f"Using transport: {os.environ.get('MCP_TRANSPORT', 'streamable-http')}")
    
    # Manual connection management for more control
    factory = None
    try:
        # Initialize and start the factory
        factory = McpToolsFactory()
        factory.start()
        
        all_tools = factory.get_tools()
        print(f"\nConnected! Available tools: {[tool.name for tool in all_tools]}")
        
        # You can filter tools for different agents if needed
        # For example, if you have search and file tools:
        # search_tools = [t for t in all_tools if 'search' in t.name.lower()]
        # file_tools = [t for t in all_tools if 'file' in t.name.lower()]
        
        # Create a researcher agent with all tools
        researcher = Agent(
            role='Senior Researcher',
            goal='Research and gather comprehensive information from various sources',
            backstory=(
                'You are an experienced researcher with expertise in finding '
                'and validating information from multiple data sources. You have '
                'access to powerful MCP tools for searching and data retrieval.'
            ),
            tools=all_tools,
            verbose=True
        )

        # Create an analyst agent with all tools
        analyst = Agent(
            role='Data Analyst',
            goal='Analyze research findings and extract key insights',
            backstory=(
                'You are a skilled data analyst who excels at processing '
                'information and identifying patterns and trends. You use '
                'MCP tools to access and analyze data efficiently.'
            ),
            tools=all_tools,
            verbose=True
        )

        # Create a writer agent with all tools
        writer = Agent(
            role='Technical Writer',
            goal='Create comprehensive reports based on research and analysis',
            backstory=(
                'You are a skilled technical writer who excels at creating '
                'clear, well-structured documents. You can use MCP tools to '
                'save reports and manage documentation.'
            ),
            tools=all_tools,
            verbose=True
        )

        # Define sequential tasks
        research_task = Task(
            description=(
                'Research the latest developments in quantum computing. '
                'Focus on recent breakthroughs, practical applications, '
                'and major players in the field. Use all available MCP tools '
                'to gather comprehensive information.'
            ),
            agent=researcher,
            expected_output='Detailed research findings about quantum computing with sources'
        )

        analysis_task = Task(
            description=(
                'Analyze the research findings about quantum computing. '
                'Identify key trends, breakthrough technologies, and potential '
                'impact on various industries. Highlight the most significant developments.'
            ),
            agent=analyst,
            expected_output='Analytical summary with key trends and insights',
            context=[research_task]  # Depends on research_task
        )

        writing_task = Task(
            description=(
                'Based on the research and analysis, write a comprehensive '
                'executive report about quantum computing developments. '
                'Include an executive summary, key findings, trend analysis, '
                'and future outlook. If file writing tools are available, '
                'save the report to a file.'
            ),
            agent=writer,
            expected_output='A well-written executive report on quantum computing',
            context=[research_task, analysis_task]  # Depends on both previous tasks
        )

        # Create and run the crew with sequential process
        crew = Crew(
            agents=[researcher, analyst, writer],
            tasks=[research_task, analysis_task, writing_task],
            process=Process.sequential,
            verbose=True
        )

        print("\nStarting crew execution...\n")
        result = crew.kickoff()

        print('\n' + '='*60)
        print('FINAL RESULT:')
        print('='*60)
        print(result)
        print('='*60)

    except ValueError as e:
        print(f"\nConfiguration error: {e}")
    except Exception as e:
        print(f"\nError during execution: {e}")
        print("\nTroubleshooting:")
        print("1. Verify MCP server is running and accessible")
        print("2. Check server logs for any errors")
        print("3. Ensure you have network connectivity")
    finally:
        # Always clean up the connection
        if factory and factory.is_connected:
            print("\nClosing connection to MCP server...")
            factory.stop()
            print("Connection closed successfully.")


if __name__ == '__main__':
    main()
