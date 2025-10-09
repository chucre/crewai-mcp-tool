"""
MCP Tools for CrewAI

This module provides a CrewAI tool that connects to MCP (Model Context Protocol) servers
via HTTP/SSE transport and executes tools dynamically.
"""

import os
from typing import Optional, Dict, Any, ClassVar
from crewai.tools import BaseTool
from pydantic import BaseModel, Field, PrivateAttr
from crewai_tools import MCPServerAdapter


class McpToolInput(BaseModel):
    """Input schema for MCP Tool execution."""
    
    server_url: Optional[str] = Field(
        default=None,
        description=(
            "URL of the MCP server to connect to. "
            "Example: http://localhost:8001/mcp or https://api.example.com/mcp. "
            "If not provided, uses the configured server_url or MCP_SERVER_URL environment variable."
        ),
        examples=["http://localhost:8001/mcp", "https://api.example.com/mcp"]
    )
    
    transport: Optional[str] = Field(
        default=None,
        description=(
            "Transport protocol: 'streamable-http' (default), 'sse', or 'stdio'. "
            "If not provided, uses the configured transport."
        ),
        examples=["streamable-http", "sse", "stdio"]
    )
    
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
    
    Connection Management:
        - Connections are cached per (server_url, transport) combination
        - Reused across multiple tool executions for efficiency
        - Automatically established on first use with given URL
    
    Configuration Priority (highest to lowest):
        1. Runtime parameters (server_url, transport in tool execution)
        2. Tool configuration fields (set via UI or constructor)
        3. Environment variables (MCP_SERVER_URL, MCP_TRANSPORT, MCP_API_KEY)
    
    Environment Variables:
        MCP_SERVER_URL: Default server URL if not provided at runtime
        MCP_TRANSPORT: Default transport type (default: "streamable-http")
        MCP_API_KEY: Optional API key for authentication
    
    Supported Transports:
        - streamable-http: HTTP-based transport with streaming support (default)
        - sse: Server-Sent Events transport
        - stdio: Standard input/output transport (for local servers)
    
    Example:
        # Can be called without any configuration
        tool = McpTool()
        
        # Runtime configuration per execution
        result = tool._run(
            server_url="http://localhost:8001/mcp",
            tool_name="search",
            tool_arguments={"query": "AI"}
        )
        
        # Or configure once
        tool = McpTool(server_url="http://localhost:8001/mcp")
        result = tool._run(tool_name="search", tool_arguments={"query": "AI"})
    """
    
    name: str = "MCP Tool"
    description: str = (
        "Connects to an MCP (Model Context Protocol) server and executes tools dynamically. "
        "This tool provides access to any tools available on the configured MCP server. "
        "You can specify the server URL at runtime or configure it once. "
        "Use this to interact with remote services, APIs, and data sources through the MCP protocol."
    )
    
    # Configuration fields (appear in CrewAI UI during tool setup) - now optional
    server_url: Optional[str] = Field(
        default=None,
        description=(
            "Default URL of the MCP server to connect to. "
            "Can be overridden at runtime. "
            "Example: http://localhost:8001/mcp or https://api.example.com/mcp."
        ),
        examples=["http://localhost:8001/mcp", "https://api.example.com/mcp"]
    )
    
    transport: str = Field(
        default="streamable-http",
        description=(
            "Default transport protocol. Can be overridden at runtime. "
            "Options: 'streamable-http' (default), 'sse', or 'stdio'."
        ),
        examples=["streamable-http", "sse", "stdio"]
    )
    
    # Execution inputs (appear when tool is used by agent)
    args_schema: type[BaseModel] = McpToolInput
    
    # Class-level connection cache (shared across all instances)
    _connection_cache: ClassVar[Dict[tuple, MCPServerAdapter]] = {}
    
    # Private attributes (not visible in tool signature)
    _default_server_url: Optional[str] = PrivateAttr(default=None)
    _default_transport: str = PrivateAttr(default="streamable-http")
    _headers: Dict[str, str] = PrivateAttr(default_factory=dict)
    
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
            server_url: Default URL of the MCP server. Can be overridden at runtime.
                Example: "http://localhost:8001/mcp"
            transport: Default transport type. Can be overridden at runtime.
                Options: "streamable-http" (default), "sse", or "stdio"
            headers: Optional HTTP headers for authentication.
                Example: {"Authorization": "Bearer token"}
            **kwargs: Additional arguments for BaseTool
        
        Note: All parameters are optional. Server URL can be provided at runtime.
        
        Environment Variables (used as fallback):
            MCP_SERVER_URL: Default server URL
            MCP_TRANSPORT: Default transport type
            MCP_API_KEY: API key (adds "Authorization: Bearer <key>" header)
        """
        super().__init__(server_url=server_url, transport=transport, **kwargs)
        
        # Get defaults from parameter, class field, or environment variable
        # No validation - everything is optional now
        self._default_server_url = (
            server_url or 
            self.server_url or 
            os.environ.get('MCP_SERVER_URL')
        )
        
        self._default_transport = (
            transport or 
            self.transport or 
            os.environ.get('MCP_TRANSPORT', 'streamable-http')
        )
        
        # Setup headers with optional API key
        self._headers = headers or {}
        if not self._headers and os.environ.get('MCP_API_KEY'):
            self._headers['Authorization'] = f"Bearer {os.environ.get('MCP_API_KEY')}"
    
    def _get_connection(self, server_url: str, transport: str) -> MCPServerAdapter:
        """
        Get or create a cached connection for the given server URL and transport.
        
        Args:
            server_url: URL of the MCP server
            transport: Transport protocol
        
        Returns:
            MCPServerAdapter instance (cached or newly created)
        
        Raises:
            Exception: If connection fails
        """
        # Create cache key
        cache_key = (server_url, transport)
        
        # Return cached connection if exists and is connected
        if cache_key in self._connection_cache:
            adapter = self._connection_cache[cache_key]
            if adapter.is_connected:
                return adapter
            # If not connected, remove from cache and create new
            del self._connection_cache[cache_key]
        
        # Create new connection
        try:
            server_params = {
                "url": server_url,
                "transport": transport
            }
            
            if self._headers:
                server_params["headers"] = self._headers
            
            adapter = MCPServerAdapter(server_params)
            adapter.start()
            
            # Cache the connection
            self._connection_cache[cache_key] = adapter
            
            return adapter
            
        except Exception as e:
            raise Exception(
                f"Failed to connect to MCP server at {server_url} "
                f"with transport {transport}. "
                f"Please verify the server is running and accessible. "
                f"Error: {str(e)}"
            ) from e
    
    def _run(
        self,
        tool_name: str,
        server_url: Optional[str] = None,
        transport: Optional[str] = None,
        tool_arguments: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Execute an MCP tool.
        
        This method connects to the MCP server (using cached connection if available),
        finds the requested tool, and executes it with the provided arguments.
        
        Args:
            tool_name: Name of the tool to execute from the MCP server.
                Examples: "search", "fetch_url", "analyze_data"
            server_url: URL of the MCP server. If not provided, uses default.
                Example: "http://localhost:8001/mcp"
            transport: Transport protocol. If not provided, uses default.
                Options: "streamable-http", "sse", "stdio"
            tool_arguments: Optional dictionary of arguments to pass to the tool.
                Format: {"param1": "value1", "param2": "value2"}
                Example: {"query": "AI trends", "limit": 10}
        
        Returns:
            String result of the tool execution, or error message if execution fails.
        
        Raises:
            ValueError: If no server URL is available
        
        Example:
            result = tool._run(
                server_url="http://localhost:8001/mcp",
                tool_name="search",
                tool_arguments={"query": "artificial intelligence"}
            )
        """
        try:
            # Resolve server URL (runtime > default > error)
            resolved_url = server_url or self._default_server_url
            if not resolved_url:
                return (
                    "Error: MCP server URL not provided. "
                    "Please provide server_url in the tool call, configure it in tool settings, "
                    "or set MCP_SERVER_URL environment variable. "
                    "Example: server_url='http://localhost:8001/mcp'"
                )
            
            # Resolve transport (runtime > default)
            resolved_transport = transport or self._default_transport
            
            # Get or create connection (cached per URL+transport)
            adapter = self._get_connection(resolved_url, resolved_transport)
            
            # Get available tools from server
            available_tools = adapter.tools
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
                    f'Error: Tool "{tool_name}" not found on MCP server at {resolved_url}.\n'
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
                f'Server: {resolved_url if resolved_url else "not specified"}'
            )
    
    @classmethod
    def clear_connection_cache(cls):
        """Clear all cached connections. Useful for cleanup or testing."""
        for adapter in cls._connection_cache.values():
            try:
                if adapter.is_connected:
                    adapter.stop()
            except:
                pass
        cls._connection_cache.clear()
    
    def __del__(self):
        """Cleanup is handled by connection cache, no per-instance cleanup needed."""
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
