from crewai.tools import BaseTool
from typing import List, Dict, Any, Optional
import json
import asyncio
from pydantic import Field, PrivateAttr


class McpClientTool(BaseTool):
    name: str = 'MCP Client Tool'
    description: str = (
        'Executes tools via MCP (Model Context Protocol) servers. '
        'Provide the tool_name you want to execute and optional arguments as JSON. '
        'Example: tool_name="search", tool_args=\'{"query": "AI trends"}\''
    )

    # Configuration stored as private attributes (not shown as inputs)
    _available_tools: List[str] = PrivateAttr(default_factory=list)
    _json_config: Dict[str, Any] = PrivateAttr(default_factory=dict)

    def __init__(self, available_tools: List[str] = None, json_config: Dict[str, Any] = None, **kwargs):
        super().__init__(**kwargs)
        self._available_tools = available_tools or []
        self._json_config = json_config or {}

    def _run(
        self,
        tool_name: str,
        tool_args: str = '{}'
    ) -> str:
        '''
        Execute an MCP tool synchronously.
        
        Args:
            tool_name: Name of the tool to execute from the available_tools list
            tool_args: JSON string of arguments to pass to the tool (default: '{}')
        
        Returns:
            String result of the tool execution
        '''
        try:
            # Parse tool_args from JSON string
            args_dict = json.loads(tool_args) if isinstance(tool_args, str) else tool_args
            
            # Run the async method in a new event loop
            return asyncio.run(self._async_run(tool_name, args_dict))
        except json.JSONDecodeError as e:
            return f'Error parsing tool_args JSON: {str(e)}'
        except Exception as e:
            return f'Error executing MCP tool: {str(e)}'

    async def _async_run(
        self,
        tool_name: str,
        tool_args: Optional[Dict[str, Any]] = None
    ) -> str:
        '''
        Execute an MCP tool asynchronously.
        
        Args:
            tool_name: Name of the tool to execute from the available_tools list
            tool_args: Optional dictionary of arguments to pass to the tool
        
        Returns:
            String result of the tool execution
        '''
        try:
            # Validate tool availability
            if self._available_tools and tool_name not in self._available_tools:
                return (
                    f'Tool "{tool_name}" is not in the available tools list. '
                    f'Available tools: {", ".join(self._available_tools)}'
                )

            # Initialize MCP client based on configuration
            if not self._json_config:
                return 'Error: MCP configuration is empty'

            # Get server configuration
            mcp_servers = self._json_config.get('mcpServers', {})
            if not mcp_servers:
                return 'Error: No MCP servers configured in json_config'

            # Import MCP client components
            try:
                from mcp import ClientSession, StdioServerParameters
                from mcp.client.stdio import stdio_client
            except ImportError:
                return (
                    'Error: MCP package not installed. '
                    'Please install it with: pip install mcp'
                )

            # Execute tool on the first configured server
            # (You can extend this to support multiple servers)
            server_name = list(mcp_servers.keys())[0]
            server_config = mcp_servers[server_name]

            # Extract command and args from config
            command = server_config.get('command', '')
            args = server_config.get('args', [])
            env = server_config.get('env', None)

            if not command:
                return f'Error: No command specified for server "{server_name}"'

            # Create server parameters
            server_params = StdioServerParameters(
                command=command,
                args=args,
                env=env
            )

            # Connect to MCP server and execute tool
            async with stdio_client(server_params) as (read, write):
                async with ClientSession(read, write) as session:
                    # Initialize the session
                    await session.initialize()

                    # List available tools from server
                    tools_list = await session.list_tools()
                    
                    # Find the requested tool
                    tool_found = None
                    for tool in tools_list.tools:
                        if tool.name == tool_name:
                            tool_found = tool
                            break
                    
                    if not tool_found:
                        return (
                            f'Tool "{tool_name}" not found on server. '
                            f'Available tools: {[t.name for t in tools_list.tools]}'
                        )

                    # Execute the tool
                    result = await session.call_tool(
                        tool_name,
                        arguments=tool_args or {}
                    )

                    # Format and return the result
                    if hasattr(result, 'content'):
                        return json.dumps(result.content, indent=2)
                    else:
                        return str(result)

        except Exception as e:
            return f'Error during MCP tool execution: {str(e)}'


class McpClientToolSimple(BaseTool):
    '''
    A simplified version of the MCP Client Tool that takes configuration as string arguments.
    This is useful for simpler use cases where you want to pass config inline.
    '''
    name: str = 'MCP Client Tool Simple'
    description: str = (
        'A simplified MCP client tool. Accepts available_tools as a comma-separated '
        'string and json_config as a JSON string.'
    )

    def _run(
        self,
        available_tools: str,
        json_config: str,
        tool_name: str,
        tool_args: Optional[str] = None
    ) -> str:
        '''
        Execute an MCP tool with string-based configuration.
        
        Args:
            available_tools: Comma-separated list of available tool names
            json_config: JSON string containing MCP configuration
            tool_name: Name of the tool to execute
            tool_args: Optional JSON string of arguments to pass to the tool
        
        Returns:
            String result of the tool execution
        '''
        try:
            # Parse inputs
            tools_list = [t.strip() for t in available_tools.split(',')]
            config_dict = json.loads(json_config)
            args_dict = json.loads(tool_args) if tool_args else None

            # Create full MCP client tool and execute
            mcp_tool = McpClientTool(
                available_tools=tools_list,
                json_config=config_dict
            )

            return mcp_tool._run(tool_name, json.dumps(args_dict) if args_dict else '{}')

        except json.JSONDecodeError as e:
            return f'Error parsing JSON: {str(e)}'
        except Exception as e:
            return f'Error: {str(e)}'
