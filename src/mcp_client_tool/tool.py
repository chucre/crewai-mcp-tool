"""
MCP Tools for CrewAI

This module provides a CrewAI tool that connects to MCP (Model Context Protocol) servers
via HTTP/SSE transport and executes tools dynamically.
"""

import os
from typing import Optional, Dict, Any
from crewai.tools import BaseTool
from pydantic import BaseModel, Field, PrivateAttr
from crewai_tools import MCPServerAdapter


class McpToolInput(BaseModel):
    """Input schema for MCP Tool execution."""
    
    tool_name: str = Field(
        ...,
        description="Name of the tool to execute on the MCP server (e.g., 'search', 'fetch', 'analyze')",
        examples=["search", "fetch_url", "analyze_data"]
    )
    tool_arguments: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Arguments to pass to the tool as a dictionary. Format: {'param1': 'value1', 'param2': 'value2'}",
        examples=[{"query": "AI trends"}, {"url": "https://example.com"}]
    )


class McpTool(BaseTool):
    """
    A CrewAI tool that connects to MCP servers and executes tools dynamically.
    
    This tool acts as a bridge between CrewAI agents and MCP (Model Context Protocol) 
    servers, allowing agents to execute any tool available on the configured MCP server.
    
    Configuration:
        The tool can be configured via:
        1. Tool configuration fields (server_url, transport) - shown in UI
        2. Constructor parameters 
        3. Environment variables (MCP_SERVER_URL, MCP_TRANSPORT, MCP_API_KEY)
    
    Environment Variables (fallback if fields not set):
        MCP_SERVER_URL: The URL of the MCP server
        MCP_TRANSPORT: The transport type (default: "streamable-http")
        MCP_API_KEY: Optional API key for authentication
    
    Supported Transports:
        - streamable-http: HTTP-based transport with streaming support (default)
        - sse: Server-Sent Events transport
        - stdio: Standard input/output transport (for local servers)
    
    Example:
        # Using environment variables
        export MCP_SERVER_URL="http://localhost:8001/mcp"
        tool = McpTool()
        
        # Or with explicit configuration
        tool = McpTool(
            server_url="http://localhost:8001/mcp",
            transport="streamable-http"
        )
        
        # Use with agent
        agent = Agent(tools=[tool], ...)
    """
    
    name: str = "MCP Tool"
    description: str = (
        "Connects to an MCP (Model Context Protocol) server and executes tools dynamically. "
        "This tool provides access to any tools available on the configured MCP server. "
        "You need to specify the tool name and optionally provide arguments. "
        "Use this to interact with remote services, APIs, and data sources through the MCP protocol."
    )
    
    # Configuration fields (appear in CrewAI UI during tool setup)
    server_url: Optional[str] = Field(
        default=None,
        description=(
            "URL of the MCP server to connect to. "
            "Example: http://localhost:8001/mcp or https://api.example.com/mcp. "
            "If not provided, reads from MCP_SERVER_URL environment variable."
        ),
        examples=["http://localhost:8001/mcp", "https://api.example.com/mcp"]
    )
    
    transport: str = Field(
        default="streamable-http",
        description=(
            "Transport protocol to use for communication with the MCP server. "
            "Options: 'streamable-http' (default, for HTTP streaming), "
            "'sse' (Server-Sent Events), or 'stdio' (for local processes)."
        ),
        examples=["streamable-http", "sse", "stdio"]
    )
    
    # Execution inputs (appear when tool is used by agent)
    args_schema: type[BaseModel] = McpToolInput
    
    # Private attributes (not visible in tool signature)
    _adapter: Optional[MCPServerAdapter] = PrivateAttr(default=None)
    _server_url: str = PrivateAttr()
    _server_transport: str = PrivateAttr()
    _headers: Dict[str, str] = PrivateAttr(default_factory=dict)
    _is_connected: bool = PrivateAttr(default=False)
    
    def __init__(
        self,
        server_url: Optional[str] = None,
        transport: str = "streamable-http",
        headers: Optional[Dict[str, str]] = None,
        **kwargs
    ):
        """
        Initialize the MCP tool.
        
        Args:
            server_url: URL of the MCP server. Example: "http://localhost:8001/mcp"
                If not provided, reads from MCP_SERVER_URL environment variable.
            transport: Transport type. Options: "streamable-http" (default), "sse", or "stdio"
            headers: Optional HTTP headers for authentication. Example: {"Authorization": "Bearer token"}
                If not provided and MCP_API_KEY env var is set, adds Authorization header automatically.
            **kwargs: Additional arguments for BaseTool
        
        Raises:
            ValueError: If server_url is not provided and MCP_SERVER_URL env var is not set
        
        Environment Variables:
            MCP_SERVER_URL: Server URL (e.g., "http://localhost:8001/mcp")
            MCP_TRANSPORT: Transport type (default: "streamable-http")
            MCP_API_KEY: API key for authentication (adds "Authorization: Bearer <key>" header)
        """
        super().__init__(server_url=server_url, transport=transport, **kwargs)
        
        # Get URL from parameter, class field, or environment variable
        self._server_url = server_url or self.server_url or os.environ.get('MCP_SERVER_URL', '')
        if not self._server_url:
            raise ValueError(
                "MCP server URL must be provided either as 'server_url' parameter, "
                "class field, or via MCP_SERVER_URL environment variable. "
                "Example: export MCP_SERVER_URL='http://localhost:8001/mcp'"
            )
        
        # Get transport from parameter, class field, or environment variable
        self._server_transport = os.environ.get('MCP_TRANSPORT', transport or self.transport)
        
        # Setup headers with optional API key
        self._headers = headers or {}
        if not self._headers and os.environ.get('MCP_API_KEY'):
            self._headers['Authorization'] = f"Bearer {os.environ.get('MCP_API_KEY')}"
        
        # Don't auto-connect in __init__ - will connect on first use
        self._adapter = None
        self._is_connected = False
    
    def _ensure_connection(self) -> None:
        """Ensure connection to MCP server is established."""
        if self._is_connected and self._adapter:
            return
        
        try:
            server_params = {
                "url": self._server_url,
                "transport": self._server_transport
            }
            
            if self._headers:
                server_params["headers"] = self._headers
            
            self._adapter = MCPServerAdapter(server_params)
            self._adapter.start()
            self._is_connected = True
        except Exception as e:
            raise Exception(
                f"Failed to connect to MCP server at {self._server_url} "
                f"with transport {self._server_transport}. "
                f"Please verify the server is running and accessible. "
                f"Error: {str(e)}"
            ) from e
    
    def _get_available_tools(self) -> list:
        """Get list of available tools from the MCP server."""
        self._ensure_connection()
        if self._adapter:
            return self._adapter.tools
        return []
    
    def _run(
        self,
        tool_name: str,
        tool_arguments: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Execute an MCP tool.
        
        This method connects to the MCP server (if not already connected),
        finds the requested tool, and executes it with the provided arguments.
        
        Args:
            tool_name: Name of the tool to execute from the MCP server.
                      Examples: "search", "fetch_url", "analyze_data"
            tool_arguments: Optional dictionary of arguments to pass to the tool.
                           Format: {"param1": "value1", "param2": "value2"}
                           Example: {"query": "AI trends", "limit": 10}
        
        Returns:
            String result of the tool execution, or error message if execution fails.
        
        Example:
            result = tool._run(
                tool_name="search",
                tool_arguments={"query": "artificial intelligence"}
            )
        """
        try:
            # Ensure we're connected
            self._ensure_connection()
            
            # Get available tools
            available_tools = self._get_available_tools()
            tool_names = [t.name for t in available_tools]
            
            # Find the requested tool
            target_tool = None
            for tool in available_tools:
                if tool.name == tool_name:
                    target_tool = tool
                    break
            
            if not target_tool:
                available_list = ", ".join(tool_names) if tool_names else "No tools available"
                return (
                    f'Error: Tool "{tool_name}" not found on MCP server.\n'
                    f'Available tools: {available_list}\n'
                    f'Please check the tool name and try again.'
                )
            
            # Execute the tool using its _run method
            if tool_arguments:
                result = target_tool._run(**tool_arguments)
            else:
                result = target_tool._run()
            
            return str(result)
            
        except TypeError as e:
            return (
                f'Error: Invalid arguments for tool "{tool_name}". '
                f'Please check the required parameters. Details: {str(e)}'
            )
        except Exception as e:
            return (
                f'Error executing MCP tool "{tool_name}": {str(e)}\n'
                f'Server: {self._server_url}'
            )
    
    def __del__(self):
        """Cleanup connection when tool is destroyed."""
        if self._adapter and self._is_connected:
            try:
                self._adapter.stop()
            except:
                pass


class McpToolsFactory:
    """
    Factory class for connecting to MCP servers and retrieving tools.
    
    This class provides an alternative way to work with MCP servers by
    getting all tools as individual CrewAI tool objects.
    
    Note: For CrewAI tool publishing, use McpTool instead.
    This factory is useful when you want direct access to all MCP tools.
    
    Example:
        with McpToolsFactory() as tools:
            agent = Agent(tools=tools, ...)
    """
    
    def __init__(
        self,
        url: Optional[str] = None,
        transport: str = "streamable-http",
        headers: Optional[Dict[str, str]] = None
    ):
        """
        Initialize the MCP tools factory.
        
        Args:
            url: URL of the MCP server. If not provided, reads from MCP_SERVER_URL env var.
            transport: Transport type. Options: "streamable-http", "sse", "stdio".
            headers: Optional HTTP headers for authentication.
        """
        # Get URL from parameter or environment variable
        self.url = url or os.environ.get('MCP_SERVER_URL')
        if not self.url:
            raise ValueError(
                "MCP server URL must be provided either as 'url' parameter or "
                "via MCP_SERVER_URL environment variable"
            )
        
        # Get transport from parameter or environment variable
        self.transport = os.environ.get('MCP_TRANSPORT', transport)
        
        # Setup headers with optional API key
        self.headers = headers or {}
        if not self.headers and os.environ.get('MCP_API_KEY'):
            self.headers['Authorization'] = f"Bearer {os.environ.get('MCP_API_KEY')}"
        
        # Initialize server parameters
        self.server_params = {
            "url": self.url,
            "transport": self.transport
        }
        
        # Add headers if provided
        if self.headers:
            self.server_params["headers"] = self.headers
        
        # Initialize adapter as None (will be set on start)
        self._adapter: Optional[MCPServerAdapter] = None
        self._tools: Optional[list] = None
    
    def start(self) -> None:
        """Start the connection to the MCP server."""
        if self._adapter is not None:
            raise RuntimeError("Factory is already started. Call stop() before starting again.")
        
        try:
            self._adapter = MCPServerAdapter(self.server_params)
            self._adapter.start()
            self._tools = self._adapter.tools
        except Exception as e:
            self._adapter = None
            self._tools = None
            raise Exception(
                f"Failed to connect to MCP server at {self.url} with transport {self.transport}. "
                f"Error: {str(e)}"
            ) from e
    
    def stop(self) -> None:
        """Stop the connection to the MCP server."""
        if self._adapter and self._adapter.is_connected:
            self._adapter.stop()
        self._adapter = None
        self._tools = None
    
    def get_tools(self) -> list:
        """Get the list of tools from the MCP server."""
        if self._tools is None:
            raise RuntimeError(
                "Tools not available. Call start() first or use context manager."
            )
        return self._tools
    
    @property
    def tools(self) -> list:
        """Convenience property to access tools."""
        return self.get_tools()
    
    @property
    def is_connected(self) -> bool:
        """Check if the factory is connected to the MCP server."""
        return self._adapter is not None and self._adapter.is_connected
    
    def __enter__(self):
        """Context manager entry - starts the connection."""
        self.start()
        return self.get_tools()
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - stops the connection."""
        self.stop()
        return False
    
    def __repr__(self) -> str:
        """String representation of the factory."""
        status = "connected" if self.is_connected else "disconnected"
        tool_count = len(self._tools) if self._tools else 0
        return (
            f"McpToolsFactory(url='{self.url}', transport='{self.transport}', "
            f"status='{status}', tools={tool_count})"
        )


# Backwards compatibility alias
# McpClientTool was renamed to McpTool in v0.2.0
# This alias ensures existing code continues to work
McpClientTool = McpTool
