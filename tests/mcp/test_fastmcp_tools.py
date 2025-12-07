#!/usr/bin/env python3
"""Test FastMCP server tool listing"""
import subprocess
import json
import time

# Start the server
process = subprocess.Popen(
    ["iv-cvgen-mcp"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
    bufsize=1
)

print("Testing iv-cvgen-mcp server tools")
print("=" * 60)

# 1. Initialize
init_request = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2024-11-05",
        "capabilities": {},
        "clientInfo": {"name": "test", "version": "1.0.0"}
    }
}

print("\n1. Initializing...")
process.stdin.write(json.dumps(init_request) + "\n")
process.stdin.flush()
init_response = process.stdout.readline()
print("OK - Server initialized")

# 2. List tools
tools_request = {
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/list",
    "params": {}
}

print("\n2. Requesting tools list...")
process.stdin.write(json.dumps(tools_request) + "\n")
process.stdin.flush()

time.sleep(1)
tools_response = process.stdout.readline()

if tools_response:
    response = json.loads(tools_response)
    if "result" in response:
        tools = response["result"].get("tools", [])
        print(f"\nFound {len(tools)} tools:")
        for tool in tools:
            print(f"  - {tool['name']}: {tool.get('description', 'No description')}")
    else:
        print("Error:", response.get("error"))

# Cleanup
process.terminate()
process.wait()
print("\n" + "=" * 60)
