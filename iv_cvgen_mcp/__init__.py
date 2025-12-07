"""
MCP (Model Context Protocol) Module
Provides MCP server for AI agent integration.
"""

from iv_cvgen_mcp.protocol import (
    MCPTool,
    MCPToolParameter,
    MCPMessage,
    MCPMessageType,
    MCPErrorCode
)
from iv_cvgen_mcp.server import ResumeGenerationMCPServer

__all__ = [
    'MCPTool',
    'MCPToolParameter',
    'MCPMessage',
    'MCPMessageType',
    'MCPErrorCode',
    'ResumeGenerationMCPServer'
]
