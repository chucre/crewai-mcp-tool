'''
Advanced example with multiple agents and MCP servers

This example demonstrates a more complex setup with multiple agents
working together using different MCP tools.
'''

from crewai import Agent, Task, Crew, Process
from mcp_client_tool import McpClientTool
import json


def load_mcp_config_from_file(config_path: str) -> dict:
    '''Load MCP configuration from a JSON file'''
    with open(config_path, 'r') as f:
        return json.load(f)


def main():
    # Load MCP configuration from file
    # You can use the mcp_config_example.json file as a template
    mcp_config = {
        'mcpServers': {
            'web-search': {
                'command': 'npx',
                'args': ['-y', '@modelcontextprotocol/server-brave-search'],
                'env': {
                    'BRAVE_API_KEY': 'your-api-key'
                }
            },
            'filesystem': {
                'command': 'npx',
                'args': ['-y', '@modelcontextprotocol/server-filesystem', '/tmp']
            }
        }
    }

    # Create separate MCP tools for different purposes
    search_tool = McpClientTool(
        available_tools=['brave_web_search'],
        json_config=mcp_config
    )

    file_tool = McpClientTool(
        available_tools=['read_file', 'write_file', 'list_directory'],
        json_config=mcp_config
    )

    # Create a researcher agent with search capabilities
    researcher = Agent(
        role='Senior Researcher',
        goal='Research and gather information from the web',
        backstory=(
            'You are an experienced researcher with expertise in finding '
            'and validating information from various sources.'
        ),
        tools=[search_tool],
        verbose=True
    )

    # Create a writer agent with file system access
    writer = Agent(
        role='Technical Writer',
        goal='Write comprehensive reports based on research findings',
        backstory=(
            'You are a skilled technical writer who excels at creating '
            'clear, well-structured documents.'
        ),
        tools=[file_tool],
        verbose=True
    )

    # Define tasks
    research_task = Task(
        description=(
            'Research the latest developments in quantum computing. '
            'Focus on recent breakthroughs and practical applications.'
        ),
        agent=researcher,
        expected_output='Detailed research findings about quantum computing'
    )

    writing_task = Task(
        description=(
            'Based on the research findings, write a comprehensive report '
            'about quantum computing developments. Save the report to a file.'
        ),
        agent=writer,
        expected_output='A well-written report saved to a file',
        context=[research_task]  # This task depends on research_task
    )

    # Create and run the crew with sequential process
    crew = Crew(
        agents=[researcher, writer],
        tasks=[research_task, writing_task],
        process=Process.sequential,
        verbose=True
    )

    # Execute the crew
    result = crew.kickoff()

    print('\n' + '='*50)
    print('FINAL RESULT:')
    print('='*50)
    print(result)


if __name__ == '__main__':
    main()


