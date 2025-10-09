"""
MCP Tools for CrewAI

This module provides a CrewAI tool that connects to MCP (Model Context Protocol) servers
via HTTP/SSE transport and executes tools dynamically.
"""

import os
from typing import Optional, Dict, Any, Type
from crewai.tools import BaseTool
from pydantic import Field, PrivateAttr
from crewai_tools import MCPServerAdapter


class McpTool(BaseTool):
    """
    A CrewAI tool that connects to MCP servers and executes tools dynamically.
    
    This tool acts as a bridge between CrewAI agents and MCP (Model Context Protocol) 
    servers, allowing agents to execute any tool available on the configured MCP server.
    
    Environment Variables:
        MCP_SERVER_URL: The URL of the MCP server (required if not passed to __init__)
        MCP_TRANSPORT: The transport type (default: "streamable-http")
        MCP_API_KEY: Optional API key for authentication
    
    Supported Transports:
        - streamable-http: HTTP-based transport with streaming support (default)
        - sse: Server-Sent Events transport
        - stdio: Standard input/output transport (for local servers)
    
    Example:
        # Using environment variables
        tool = McpTool()
        
        # Or with explicit configuration
        tool = McpTool(
            url="http://localhost:8001/mcp",
            transport="streamable-http"
        )
        
        # Use with agent
        agent = Agent(tools=[tool], ...)
    """
    
    name: str = "MCP Tool"
    description: str = (
        "Connects to an MCP (Model Context Protocol) server and executes tools. "
        "Provide the tool_name you want to execute and optional tool_arguments as a dictionary. "
        "Available tools depend on the connected MCP server. "
        "Example: tool_name='search', tool_arguments={'query': 'AI trends'}"
    )
    
    # Configuration fields (visible in tool signature)
    url: Optional[str] = Field(
        default=None,
        description="URL of the MCP server. If not provided, reads from MCP_SERVER_URL env var."
    )
    transport: str = Field(
        default="streamable-http",
        description="Transport type: 'streamable-http', 'sse', or 'stdio'"
    )
    
    # Private attributes (not visible in tool signature)
    _adapter: Optional[MCPServerAdapter] = PrivateAttr(default=None)
    _server_url: str = PrivateAttr()
    _server_transport: str = PrivateAttr()
    _headers: Dict[str, str] = PrivateAttr(default_factory=dict)
    _is_connected: bool = PrivateAttr(default=False)
    
    def __init__(
        self,
        url: Optional[str] = None,
        transport: str = "streamable-http",
        headers: Optional[Dict[str, str]] = None,
        **kwargs
    ):
        """
        Initialize the MCP tool.
        
        Args:
            url: URL of the MCP server. If not provided, reads from MCP_SERVER_URL env var.
            transport: Transport type. Options: "streamable-http", "sse", "stdio".
            headers: Optional HTTP headers for authentication.
            **kwargs: Additional arguments for BaseTool
        """
        super().__init__(url=url, transport=transport, **kwargs)
        
        # Get URL from parameter or environment variable
        self._server_url = url or os.environ.get('MCP_SERVER_URL', '')
        if not self._server_url:
            raise ValueError(
                "MCP server URL must be provided either as 'url' parameter or "
                "via MCP_SERVER_URL environment variable"
            )
        
        # Get transport from parameter or environment variable
        self._server_transport = os.environ.get('MCP_TRANSPORT', transport)
        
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
                f"with transport {self._server_transport}. Error: {str(e)}"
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
        
        Args:
            tool_name: Name of the tool to execute from the MCP server
            tool_arguments: Optional dictionary of arguments to pass to the tool
        
        Returns:
            String result of the tool execution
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
                return (
                    f'Error: Tool "{tool_name}" not found on MCP server. '
                    f'Available tools: {", ".join(tool_names)}'
                )
            
            # Execute the tool using its _run method
            if tool_arguments:
                result = target_tool._run(**tool_arguments)
            else:
                result = target_tool._run()
            
            return str(result)
            
        except Exception as e:
            return f'Error executing MCP tool "{tool_name}": {str(e)}'
    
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
