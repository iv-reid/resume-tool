#!/usr/bin/env python3
"""
MCP Server STDIO Entry Point
Uses FastMCP for official MCP protocol compatibility with Claude Code.
"""

import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Import and run the FastMCP server
from iv_cvgen_mcp.server_fastmcp import mcp


def main():
    """Main entry point for STDIO-based MCP server using FastMCP."""
    # FastMCP handles all the protocol details
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
