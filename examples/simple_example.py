'''
Simple example using the McpClientToolSimple class

This example shows how to use the simplified version of the MCP Client Tool
which accepts string-based configuration.
'''

from mcp_client_tool import McpClientToolSimple
import json


def main():
    # Initialize the simplified tool
    simple_tool = McpClientToolSimple()

    # Define configuration as JSON strings
    available_tools = 'search,fetch,analyze'
    
    json_config = json.dumps({
        'mcpServers': {
            'example-server': {
                'command': 'python',
                'args': ['path/to/server.py']
            }
        }
    })

    tool_args = json.dumps({
        'query': 'artificial intelligence',
        'limit': 10
    })

    # Execute the tool directly
    result = simple_tool._run(
        available_tools=available_tools,
        json_config=json_config,
        tool_name='search',
        tool_args=tool_args
    )

    print('\n' + '='*50)
    print('RESULT:')
    print('='*50)
    print(result)


if __name__ == '__main__':
    main()


