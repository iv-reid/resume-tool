#!/usr/bin/env python3
"""
MCP Server STDIO Entry Point
Provides MCP server accessible via stdin/stdout for Claude Desktop integration.
"""

import sys
import json
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from iv_cvgen_mcp.server import ResumeGenerationMCPServer
from iv_cvgen_mcp.protocol import MCPMessage, MCPMessageType


def main():
    """Main entry point for STDIO-based MCP server."""
    server = ResumeGenerationMCPServer()

    # Write initial capabilities to stderr for logging
    sys.stderr.write(f"MCP Server initialized with {len(server.get_available_tools())} tools\n")
    sys.stderr.flush()

    # Write initial capabilities message
    capabilities = {
        "jsonrpc": "2.0",
        "id": "init",
        "result": {
            "protocolVersion": "1.0.0",
            "serverInfo": {
                "name": "iv-cvgen",
                "version": "1.0.0"
            },
            "capabilities": {
                "tools": server.get_available_tools()
            }
        }
    }

    sys.stdout.write(json.dumps(capabilities) + "\n")
    sys.stdout.flush()

    # Process requests from stdin
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue

        try:
            request = json.loads(line)

            # Log request to stderr
            sys.stderr.write(f"Received request: {request.get('method', 'unknown')}\n")
            sys.stderr.flush()

            # Convert to MCP message
            message = MCPMessage(
                type=MCPMessageType.REQUEST,
                id=request.get("id"),
                method=request.get("method"),
                params=request.get("params", {})
            )

            # Handle message
            response = server.handle_message(message)

            # Convert response to JSON-RPC format
            if response.type == MCPMessageType.RESPONSE:
                json_response = {
                    "jsonrpc": "2.0",
                    "id": request.get("id"),
                    "result": response.result
                }
            else:  # Error
                error_info = response.error or {}
                json_response = {
                    "jsonrpc": "2.0",
                    "id": request.get("id"),
                    "error": {
                        "code": error_info.get("code", -1),
                        "message": error_info.get("message", "Unknown error")
                    }
                }

            sys.stdout.write(json.dumps(json_response) + "\n")
            sys.stdout.flush()

            # Log response to stderr
            sys.stderr.write(f"Sent response for: {request.get('method', 'unknown')}\n")
            sys.stderr.flush()

        except json.JSONDecodeError as e:
            sys.stderr.write(f"JSON decode error: {str(e)}\n")
            sys.stderr.flush()
            error_response = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {
                    "code": -32700,
                    "message": f"Parse error: {str(e)}"
                }
            }
            sys.stdout.write(json.dumps(error_response) + "\n")
            sys.stdout.flush()

        except Exception as e:
            sys.stderr.write(f"Error processing request: {str(e)}\n")
            sys.stderr.flush()
            error_response = {
                "jsonrpc": "2.0",
                "id": request.get("id") if 'request' in locals() else None,
                "error": {
                    "code": -32603,
                    "message": f"Internal error: {str(e)}"
                }
            }
            sys.stdout.write(json.dumps(error_response) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
