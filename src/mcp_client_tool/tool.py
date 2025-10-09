"""
MCP Tools Factory for CrewAI

This module provides a factory class that connects to MCP (Model Context Protocol) servers
via HTTP/SSE transport and returns tools that can be used directly by CrewAI agents.
"""

import os
from typing import List, Optional, Dict, Any
from crewai_tools import MCPServerAdapter


class McpToolsFactory:
    """
    Factory class for connecting to MCP servers and retrieving tools.
    
    This class wraps CrewAI's MCPServerAdapter to provide a simple interface
    for connecting to remote MCP servers via HTTP/SSE and retrieving tools.
    
    Environment Variables:
        MCP_SERVER_URL: The URL of the MCP server (required if not passed to __init__)
        MCP_TRANSPORT: The transport type (default: "streamable-http")
        MCP_API_KEY: Optional API key for authentication
    
    Supported Transports:
        - streamable-http: HTTP-based transport with streaming support (default)
        - sse: Server-Sent Events transport
        - stdio: Standard input/output transport (for local servers)
    
    Example:
        # Using context manager (recommended)
        with McpToolsFactory() as tools:
            agent = Agent(tools=tools, ...)
            
        # Manual connection management
        factory = McpToolsFactory(url="http://localhost:8001/mcp")
        factory.start()
        tools = factory.get_tools()
        agent = Agent(tools=tools, ...)
        factory.stop()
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
                      Defaults to "streamable-http" or MCP_TRANSPORT env var.
            headers: Optional HTTP headers for authentication. If not provided and 
                    MCP_API_KEY env var is set, adds Authorization header.
        
        Raises:
            ValueError: If URL is not provided and MCP_SERVER_URL env var is not set.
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
        self._tools: Optional[List[Any]] = None
    
    def start(self) -> None:
        """
        Start the connection to the MCP server.
        
        This method initializes the MCPServerAdapter and retrieves the available tools.
        Must be called before accessing tools if not using context manager.
        
        Raises:
            Exception: If connection to MCP server fails.
        """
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
        """
        Stop the connection to the MCP server.
        
        This method closes the connection and frees up resources.
        Should be called when done using the tools if not using context manager.
        """
        if self._adapter and self._adapter.is_connected:
            self._adapter.stop()
        self._adapter = None
        self._tools = None
    
    def get_tools(self) -> List[Any]:
        """
        Get the list of tools from the MCP server.
        
        Returns:
            List of tool objects that can be passed to CrewAI agents.
        
        Raises:
            RuntimeError: If called before start() or after stop().
        """
        if self._tools is None:
            raise RuntimeError(
                "Tools not available. Call start() first or use context manager."
            )
        return self._tools
    
    @property
    def tools(self) -> List[Any]:
        """
        Convenience property to access tools.
        
        Returns:
            List of tool objects that can be passed to CrewAI agents.
        """
        return self.get_tools()
    
    @property
    def is_connected(self) -> bool:
        """
        Check if the factory is connected to the MCP server.
        
        Returns:
            True if connected, False otherwise.
        """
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
