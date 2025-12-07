#!/usr/bin/env python3
"""
Standalone script to start the MCP server for testing/debugging.
This can be used to verify the server runs correctly before connecting from Claude Code.
"""
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

# Import and run the server
from mcp.server_stdio import main

if __name__ == "__main__":
    print("Starting iv-cvgen MCP Server...", file=sys.stderr)
    print("Press Ctrl+C to stop", file=sys.stderr)
    print("=" * 50, file=sys.stderr)

    try:
        main()
    except KeyboardInterrupt:
        print("\nServer stopped by user", file=sys.stderr)
        sys.exit(0)
    except Exception as e:
        print(f"\nServer error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc(file=sys.stderr)
        sys.exit(1)
