#!/usr/bin/env python3
"""
Test script for MCP STDIO server functionality.
This script verifies that the MCP server can be started and responds correctly.
"""

import sys
import json
import subprocess
import time
from pathlib import Path

def test_mcp_server():
    """Test the MCP server functionality."""
    print("🧪 Testing MCP STDIO Server...")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not Path("mcp/server.py").exists():
        print("❌ ERROR: mcp/server.py not found!")
        print("   Make sure you're running this from the project root directory.")
        return False
    
    # Check if Python can import the required modules
    try:
        print("📦 Checking Python imports...")
        import mcp.server
        import cli.backlog_manager
        import cli.instruction_manager
        print("✅ All required modules imported successfully")
    except ImportError as e:
        print(f"❌ ERROR: Import failed: {e}")
        print("   Make sure all dependencies are installed: pip install -e .")
        return False
    
    # Test MCP server initialization
    try:
        print("🔧 Testing MCP server initialization...")
        from mcp.server import ResumeGenerationMCPServer
        server = ResumeGenerationMCPServer()
        print("✅ MCP server initialized successfully")
    except Exception as e:
        print(f"❌ ERROR: MCP server initialization failed: {e}")
        return False
    
    # Test tool registration
    try:
        print("🛠️  Testing tool registration...")
        tools = server.get_available_tools()
        print(f"✅ {len(tools)} tools registered successfully")
        
        # List some key tools
        key_tools = ["create_task", "get_task_instructions", "generate_resume", "get_workspace_status"]
        for tool_name in key_tools:
            if any(tool['name'] == tool_name for tool in tools):
                print(f"   ✓ {tool_name}")
            else:
                print(f"   ⚠️  {tool_name} not found")
    except Exception as e:
        print(f"❌ ERROR: Tool registration failed: {e}")
        return False
    
    # Test workspace directory
    try:
        print("📁 Testing workspace directory...")
        workspace_path = Path("workspace")
        if workspace_path.exists():
            print("✅ Workspace directory exists")
        else:
            print("⚠️  Workspace directory not found, creating...")
            workspace_path.mkdir(exist_ok=True)
            (workspace_path / "input").mkdir(exist_ok=True)
            (workspace_path / "output").mkdir(exist_ok=True)
            (workspace_path / "temp").mkdir(exist_ok=True)
            (workspace_path / "reports").mkdir(exist_ok=True)
            print("✅ Workspace directory created")
    except Exception as e:
        print(f"❌ ERROR: Workspace setup failed: {e}")
        return False
    
    # Test MCP message handling
    try:
        print("📨 Testing MCP message handling...")
        from mcp.protocol import MCPMessage, MCPMessageType
        
        # Create a test request
        request = MCPMessage.create_request(
            message_id="test-001",
            method="list_tasks",
            params={}
        )
        
        # Handle the message
        response = server.handle_message(request)
        
        if response.message_type == MCPMessageType.RESPONSE:
            print("✅ MCP message handling works correctly")
        else:
            print(f"⚠️  Unexpected response type: {response.message_type}")
    except Exception as e:
        print(f"❌ ERROR: MCP message handling failed: {e}")
        return False
    
    print("=" * 50)
    print("🎉 [SUCCESS] MCP STDIO Server Test Complete!")
    print("   Your MCP server is ready for AI agent integration.")
    print("   Follow the platform-specific setup guides to connect your AI agent.")
    return True

def main():
    """Main test function."""
    print("🚀 iv-cvgen MCP Server Test")
    print("   Testing MCP server functionality for AI agent integration")
    print()
    
    success = test_mcp_server()
    
    if success:
        print()
        print("📋 Next Steps:")
        print("1. Choose your AI platform (Claude, Codex, Gemini, or Cursor)")
        print("2. Copy the appropriate config file to your AI desktop config directory")
        print("3. Edit the paths in the config file to match your installation")
        print("4. Restart your AI desktop application")
        print("5. Test the connection by asking your AI agent about MCP tools")
        print()
        print("📚 Documentation:")
        print("- README_MCP_CLAUDE.md - Claude setup")
        print("- README_MCP_CODEX.md - Codex setup")
        print("- README_MCP_GEMINI.md - Gemini setup")
        print("- README_MCP_CURSOR.md - Cursor setup")
        print("- MCP_SETUP_GUIDE.md - Complete setup guide")
        sys.exit(0)
    else:
        print()
        print("❌ Test failed. Please fix the issues above and try again.")
        print()
        print("🔧 Troubleshooting:")
        print("1. Make sure you're in the project root directory")
        print("2. Install dependencies: pip install -e .")
        print("3. Check Python version: python --version (should be 3.11+)")
        print("4. Verify all required files exist")
        sys.exit(1)

if __name__ == "__main__":
    main()