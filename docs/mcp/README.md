# MCP Server Documentation

This directory contains all MCP (Model Context Protocol) server documentation for the `iv-cvgen` project.

## Quick Links

- **[MCP_QUICK_START.md](../../MCP_QUICK_START.md)** - Start here! Quick guide to using the MCP server
- **[ARCHITECTURE_FIX_SUMMARY.md](../ARCHITECTURE_FIX_SUMMARY.md)** - Technical details of the architecture fixes

## Documentation Files

### Setup Guides
- **SETUP_CLAUDE_CODE_GLOBAL.md** - How to configure MCP for Claude Code globally
- **SETUP_MCP_NOW.md** - Quick setup instructions
- **QUICK_START_MCP.md** - Getting started with MCP

### Integration Guides
- **README_MCP_CODEX.md** - MCP setup for Codex
- **README_MCP_CURSOR.md** - MCP setup for Cursor
- **README_MCP_GEMINI.md** - MCP setup for Gemini
- **README_MCP_SETUP.md** - General MCP setup instructions

### Status & Monitoring
- **MCP_SERVER_STATUS.md** - Server status and health checks
- **MCP_SETUP_GUIDE.md** - Detailed setup walkthrough

## Current Status

✅ **MCP Server is operational and globally available**

```bash
$ claude mcp list
iv-cvgen: iv-cvgen-mcp  - ✓ Connected
```

The server provides 17+ tools for:
- Task management
- Resume generation
- Job matching
- Workspace management
- Quality validation

## Architecture

```
iv-cvgen-mcp (FastMCP)
├── server_fastmcp.py     - FastMCP implementation
├── server_stdio_new.py   - Entry point for stdio transport
├── protocol.py           - Protocol definitions (legacy)
└── server.py            - Original server (legacy)
```

## For Developers

See [ARCHITECTURE_FIX_SUMMARY.md](../ARCHITECTURE_FIX_SUMMARY.md) for:
- Namespace collision fix
- Protocol implementation details
- Testing procedures
- File modifications

## See Also

- [Main Project README](../../README.md)
- [Profile & Template Guide](../PROFILE_AND_TEMPLATE_GUIDE.md)
- [MCP Agent Tools](../MCP_AGENT_TOOLS.md)
