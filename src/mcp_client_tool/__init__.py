"""
MCP Tools for CrewAI

Provides tools for connecting CrewAI agents to MCP (Model Context Protocol) servers
via HTTP/SSE transport.

- McpTool: A CrewAI BaseTool that executes MCP tools dynamically (for publishing)
- McpToolsFactory: A factory that returns all MCP tools as individual objects (for direct use)
- McpClientTool: Backwards compatibility alias for McpTool (deprecated, use McpTool)
"""

from .tool import McpTool, McpToolsFactory, McpClientTool

__all__ = ['McpTool', 'McpToolsFactory', 'McpClientTool']
__version__ = '0.3.5'
