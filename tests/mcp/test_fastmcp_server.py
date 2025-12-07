#!/usr/bin/env python3
"""Test FastMCP server with proper MCP protocol"""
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

# Send initialize request (MCP protocol)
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

print("=" * 60)
print("Testing iv-cvgen-mcp server with FastMCP")
print("=" * 60)

print("\n1. Sending initialize request...")
process.stdin.write(json.dumps(init_request) + "\n")
process.stdin.flush()

# Wait and read response
time.sleep(2)

# Try to read a line
try:
    response_line = process.stdout.readline()
    if response_line:
        print(f"\n2. Received response:")
        response = json.loads(response_line)
        print(json.dumps(response, indent=2))

        if "result" in response:
            print("\n✅ Server initialized successfully!")

            # Check for tools
            if "capabilities" in response.get("result", {}):
                tools = response["result"]["capabilities"].get("tools", [])
                print(f"\n3. Available tools: {len(tools)}")
                if tools:
                    print("\nSample tools:")
                    for tool in tools[:5]:
                        print(f"  - {tool.get('name')}: {tool.get('description', 'No description')}")
        else:
            print("\n❌ Server returned an error:")
            print(json.dumps(response.get("error", {}), indent=2))
    else:
        print("\n⚠️  No response received (server might still be starting)")
except json.JSONDecodeError as e:
    print(f"\n❌ Failed to parse response: {e}")
    print(f"Raw response: {response_line}")
except Exception as e:
    print(f"\n❌ Error: {e}")

# Check stderr for any errors
stderr_data = process.stderr.read()
if stderr_data:
    print(f"\n4. Server stderr output:\n{stderr_data}")

# Cleanup
process.terminate()
process.wait()

print("\n" + "=" * 60)
print("Test complete!")
print("=" * 60)
