"""
MCP Tools for CrewAI

Provides tools for connecting CrewAI agents to MCP (Model Context Protocol) servers
via HTTP/SSE transport.

- McpTool: A CrewAI BaseTool that executes MCP tools dynamically (for publishing)
- McpToolsFactory: A factory that returns all MCP tools as individual objects (for direct use)
"""

from .tool import McpTool, McpToolsFactory

__all__ = ['McpTool', 'McpToolsFactory']
__version__ = '0.2.0'
