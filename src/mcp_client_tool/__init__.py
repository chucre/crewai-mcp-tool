'''
MCP Client Tool for CrewAI

A CrewAI tool that acts as an MCP (Model Context Protocol) client.
'''

from .tool import McpClientTool, McpClientToolSimple

__all__ = ['McpClientTool', 'McpClientToolSimple']
__version__ = '0.1.0'
