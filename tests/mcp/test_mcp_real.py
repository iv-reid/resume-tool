#!/usr/bin/env python3
"""Test MCP server with a real initialize request"""
import subprocess
import json
import sys

# Start the MCP server
process = subprocess.Popen(
    ["iv-cvgen-mcp"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
    bufsize=1
)

# Send initialize request (this is what Claude Code sends)
init_request = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2024-11-05",
        "capabilities": {},
        "clientInfo": {
            "name": "test-client",
            "version": "1.0.0"
        }
    }
}

print("Sending initialize request...")
process.stdin.write(json.dumps(init_request) + "\n")
process.stdin.flush()

# Read response
print("\nWaiting for response...")
import time
time.sleep(1)

# Read stdout
stdout_data = process.stdout.read()
print(f"\nSTDOUT:\n{stdout_data}")

# Read stderr
stderr_data = process.stderr.read()
print(f"\nSTDERR:\n{stderr_data}")

# Cleanup
process.terminate()
process.wait()
