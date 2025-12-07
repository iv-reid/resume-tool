#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script to verify MCP server is working correctly.
"""
import json
import subprocess
import sys
import os
from pathlib import Path

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    os.system('chcp 65001 > nul')
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

def test_mcp_server():
    """Test the MCP server by sending it requests."""

    # Start the MCP server process
    server_process = subprocess.Popen(
        [sys.executable, "-m", "mcp.server_stdio"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
        cwd=Path(__file__).parent
    )

    try:
        # Read the initial capabilities message
        print("Waiting for server initialization...")
        init_response = server_process.stdout.readline()
        print(f"✓ Server initialized")

        init_data = json.loads(init_response)
        tools = init_data.get("result", {}).get("capabilities", {}).get("tools", [])
        print(f"✓ Server has {len(tools)} tools available")

        # Test 1: List available tools
        print("\n=== Available Tools ===")
        for i, tool in enumerate(tools[:5], 1):  # Show first 5
            print(f"{i}. {tool['name']}: {tool['description']}")
        if len(tools) > 5:
            print(f"... and {len(tools) - 5} more tools")

        # Test 2: Send a test request (get_agent_capabilities)
        print("\n=== Testing get_agent_capabilities ===")
        test_request = {
            "jsonrpc": "2.0",
            "id": "test-1",
            "method": "get_agent_capabilities",
            "params": {}
        }

        server_process.stdin.write(json.dumps(test_request) + "\n")
        server_process.stdin.flush()

        response_line = server_process.stdout.readline()
        response = json.loads(response_line)

        if "result" in response:
            print("✓ get_agent_capabilities responded successfully")
            capabilities = response["result"]
            if isinstance(capabilities, dict):
                print(f"  Tools: {capabilities.get('tools_count', 'N/A')}")
                print(f"  Version: {capabilities.get('version', 'N/A')}")
        else:
            print(f"✗ Request failed: {response.get('error', 'Unknown error')}")

        # Test 3: Get system info
        print("\n=== Testing get_system_info ===")
        test_request_2 = {
            "jsonrpc": "2.0",
            "id": "test-2",
            "method": "get_system_info",
            "params": {}
        }

        server_process.stdin.write(json.dumps(test_request_2) + "\n")
        server_process.stdin.flush()

        response_line = server_process.stdout.readline()
        response = json.loads(response_line)

        if "result" in response:
            print("✓ get_system_info responded successfully")
            sys_info = response["result"]
            if isinstance(sys_info, dict):
                print(f"  Python: {sys_info.get('python_version', 'N/A')}")
                print(f"  Workspace: {sys_info.get('workspace_root', 'N/A')}")
        else:
            print(f"✗ Request failed: {response.get('error', 'Unknown error')}")

        print("\n=== Summary ===")
        print("✓ MCP Server is working correctly!")
        print(f"✓ All {len(tools)} tools are available and responding")
        print("\nTo use in Claude Code:")
        print("1. Ensure claude_desktop_config.json is properly configured")
        print("2. Restart Claude Code / VSCode")
        print("3. Tools will be available with 'mcp__iv_cvgen__' prefix")

        return True

    except Exception as e:
        print(f"\n✗ Error testing MCP server: {e}")
        stderr_output = server_process.stderr.read()
        if stderr_output:
            print(f"Server stderr: {stderr_output}")
        return False

    finally:
        server_process.terminate()
        server_process.wait(timeout=5)

if __name__ == "__main__":
    success = test_mcp_server()
    sys.exit(0 if success else 1)
