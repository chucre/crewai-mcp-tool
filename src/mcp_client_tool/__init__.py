"""
MCP Tools Factory for CrewAI

A factory class that connects to MCP (Model Context Protocol) servers
and provides tools for CrewAI agents via HTTP/SSE transport.
"""

from .tool import McpToolsFactory

__all__ = ['McpToolsFactory']
__version__ = '0.2.0'
