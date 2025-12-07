#!/usr/bin/env python3
"""
Test MCP Server Flow
Demonstrates creating a backlog item through the MCP server.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from mcp.server import ResumeGenerationMCPServer
from mcp.protocol import MCPMessage
import json


def test_mcp_create_task():
    """Test creating a task via MCP server."""
    print("=" * 70)
    print("Testing MCP Server - Create Resume Generation Task")
    print("=" * 70)

    # Initialize MCP server
    print("\n1. Initializing MCP Server...")
    server = ResumeGenerationMCPServer(workspace_dir="workspace")
    print("   ✓ Server initialized")

    # Get available tools
    print("\n2. Available MCP Tools:")
    tools = server.get_available_tools()
    print(f"   ✓ {len(tools)} tools available:")
    for tool in tools:
        print(f"      - {tool['name']}: {tool['description']}")

    # Create a task using direct tool call
    print("\n3. Creating task via direct tool call...")
    task_result = server.call_tool(
        "create_resume_task",
        title="Generate Resume for Senior Python Developer Position",
        job_description="Senior Python Developer role at TechCorp requiring FastAPI, PostgreSQL, and AWS experience",
        profile_id="profile_001",
        priority="high"
    )

    print(f"   ✓ Task created successfully!")
    print(f"   Task ID: {task_result['task_id']}")
    print(f"   Title: {task_result['title']}")
    print(f"   Priority: {task_result['priority']}")
    print(f"   Assignee: {task_result.get('assignee', 'Unassigned')}")

    task_id = task_result['task_id']

    # Start the task using MCP
    print(f"\n4. Starting task {task_id}...")
    start_result = server.call_tool(
        "start_task",
        task_id=task_id,
        assignee="agent-claude"
    )
    print(f"   ✓ Task started: {start_result}")

    # Update task with progress notes
    print("\n5. Updating task with progress notes...")
    update_result = server.call_tool(
        "update_task",
        task_id=task_id,
        status="in-progress",
        progress_notes="Analyzing job requirements and matching with profile skills"
    )
    print(f"   ✓ Task updated: {update_result}")

    # Get task details
    print(f"\n6. Retrieving task details...")
    task_details = server.call_tool("get_task", task_id=task_id)
    print(f"   ✓ Current task status:")
    print(f"      Status: {task_details['status']}")
    print(f"      Assignee: {task_details.get('assignee', 'Unassigned')}")
    print(f"      Updated: {task_details['updated_at']}")

    # List all tasks
    print("\n7. Listing all tasks...")
    list_result = server.call_tool("list_tasks")
    print(f"   ✓ Total tasks: {list_result['count']}")
    for task in list_result['tasks']:
        print(f"      - {task['task_id']}: {task['title'][:50]}... [{task['status']}]")

    # Get statistics
    print("\n8. Getting task statistics...")
    stats = server.call_tool("get_task_statistics")
    print(f"   ✓ Statistics:")
    print(f"      Total tasks: {stats['total']}")
    print(f"      By status: {stats['by_status']}")
    print(f"      By priority: {stats['by_priority']}")

    # Test MCP message protocol
    print("\n9. Testing MCP Message Protocol...")
    request = MCPMessage.create_request(
        message_id="test-001",
        method="create_task",
        params={
            "title": "Implement ATS optimization for resume template",
            "description": "Add keyword optimization and formatting improvements",
            "priority": "medium",
            "tags": ["resume", "optimization", "ats"]
        }
    )

    print(f"   Request: {request.method}")
    response = server.handle_message(request)
    print(f"   ✓ Response type: {response.type.value}")

    if response.result:
        print(f"   ✓ Created task via message protocol:")
        print(f"      Task ID: {response.result['task_id']}")
        print(f"      Title: {response.result['title']}")

    # Complete the first task
    print(f"\n10. Completing task {task_id}...")
    complete_result = server.call_tool("complete_task", task_id=task_id)
    print(f"   ✓ Task completed: {complete_result}")

    print("\n" + "=" * 70)
    print("MCP Server Flow Test Complete! ✓")
    print("=" * 70)


if __name__ == "__main__":
    try:
        test_mcp_create_task()
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
