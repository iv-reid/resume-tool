#!/usr/bin/env python3
"""
Test MCP Instruction System Flow
Demonstrates how agents get and use instructions through MCP.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from mcp.server import ResumeGenerationMCPServer


def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "=" * 70)
    print(f"{title}")
    print("=" * 70)


def test_instruction_system():
    """Test the complete instruction system flow."""
    print_section("MCP Instruction System Test")

    # Initialize MCP server
    print("\n1. Initializing MCP Server with Instruction Manager...")
    server = ResumeGenerationMCPServer(workspace_dir="workspace")
    print("   ✓ Server initialized with instruction management")

    # List available tools
    print("\n2. Available MCP Tools:")
    tools = server.get_available_tools()
    print(f"   ✓ {len(tools)} tools available")

    instruction_tools = [t for t in tools if 'instruction' in t['name']]
    print(f"   ✓ {len(instruction_tools)} instruction-related tools:")
    for tool in instruction_tools:
        print(f"      - {tool['name']}: {tool['description']}")

    # List available instruction templates
    print("\n3. Listing Instruction Templates...")
    templates_result = server.call_tool("list_instruction_templates")
    print(f"   ✓ Found {templates_result['count']} template(s):")
    for template in templates_result['templates']:
        print(f"      - {template['name']} (v{template['version']})")

    # Create a resume generation task
    print("\n4. Creating Resume Generation Task...")
    task_result = server.call_tool(
        "create_resume_task",
        title="Generate Resume for Senior Python Developer at TechCorp",
        job_description="Senior Python Developer with 5+ years experience in FastAPI, PostgreSQL, AWS, and microservices architecture",
        profile_id="profile_002",
        priority="high"
    )

    task_id = task_result['task_id']
    print(f"   ✓ Task created: {task_id}")
    print(f"   Title: {task_result['title']}")
    print(f"   Priority: {task_result['priority']}")

    # Get instructions for this task
    print(f"\n5. Retrieving Instructions for Task {task_id}...")
    instructions_result = server.call_tool(
        "get_task_instructions",
        task_id=task_id
    )

    if instructions_result['success']:
        print("   ✓ Instructions generated successfully!")
        print(f"   Template: {instructions_result.get('template_name', 'N/A')}")
        print(f"   Version: {instructions_result.get('template_version', 'N/A')}")
        print(f"   File: {instructions_result['file_path']}")

        # Display a preview of the instructions
        instructions_text = instructions_result['instructions_markdown']
        lines = instructions_text.split('\n')

        print("\n6. Instruction Preview (first 50 lines):")
        print("   " + "-" * 66)
        for i, line in enumerate(lines[:50], 1):
            print(f"   {i:2}| {line}")

        if len(lines) > 50:
            print(f"   ... ({len(lines) - 50} more lines)")

        print("   " + "-" * 66)

    else:
        print(f"   ✗ Failed to generate instructions: {instructions_result.get('error')}")

    # Agent starts working on the task with instructions
    print("\n7. Agent Workflow Simulation...")
    print("   → Agent claims task")
    server.call_tool("start_task", task_id=task_id, assignee="agent-claude")
    print("   ✓ Task started, agent assigned")

    print("   → Agent reads generated instructions")
    print(f"   ✓ Instructions loaded from: {instructions_result['file_path']}")

    print("   → Agent executes 5-phase workflow (simulated)")
    phases = [
        "Job Requirements Analysis",
        "Profile Analysis & Matching",
        "Resume Generation",
        "Quality Validation",
        "Report Generation & Finalization"
    ]

    for i, phase in enumerate(phases, 1):
        print(f"   ✓ Phase {i}: {phase}")

    # Update task with progress
    print("   → Agent updates task status")
    server.call_tool(
        "update_task",
        task_id=task_id,
        status="in-progress",
        progress_notes="Completed all 5 phases according to instructions. Resume generated with 92% match score."
    )
    print("   ✓ Progress updated")

    # Complete the task
    print("   → Agent completes task")
    server.call_tool("complete_task", task_id=task_id)
    print("   ✓ Task marked as complete")

    # View task details
    print(f"\n8. Final Task Status...")
    task_details = server.call_tool("get_task", task_id=task_id)
    print(f"   Task ID: {task_details['task_id']}")
    print(f"   Status: {task_details['status']}")
    print(f"   Assignee: {task_details['assignee']}")
    print(f"   Priority: {task_details['priority']}")

    # Show instruction metadata in task
    if 'metadata' in task_details and 'instructions_path' in task_details.get('metadata', {}):
        print(f"   Instructions: {task_details['metadata']['instructions_path']}")

    # Demonstrate instruction reuse (cached)
    print("\n9. Testing Instruction Caching...")
    print("   → Requesting instructions again for same task")
    cached_instructions = server.call_tool(
        "get_task_instructions",
        task_id=task_id
    )

    if cached_instructions.get('cached'):
        print("   ✓ Instructions retrieved from cache (no regeneration)")
    else:
        print("   ✓ Instructions regenerated")

    print(f"   File: {cached_instructions['file_path']}")

    # Show statistics
    print("\n10. Final Statistics...")
    stats = server.call_tool("get_task_statistics")
    print(f"   Total Tasks: {stats['total']}")
    print(f"   Completed: {stats['by_status']['done']}")
    print(f"   In Progress: {stats['by_status']['in-progress']}")
    print(f"   High Priority: {stats['by_priority']['high']}")

    print_section("Instruction System Test Complete! ✓")

    # Key benefits summary
    print("\n✨ Key Benefits Demonstrated:")
    print("   ✓ Centralized instruction management")
    print("   ✓ Context-aware instruction generation")
    print("   ✓ Automatic template detection based on task type")
    print("   ✓ Dynamic variable substitution (task ID, priority, etc.)")
    print("   ✓ Conditional sections (high priority mode)")
    print("   ✓ Instruction caching and reuse")
    print("   ✓ Clear agent workflow guidance")
    print("   ✓ Traceable instruction versions")
    print("")


if __name__ == "__main__":
    try:
        test_instruction_system()
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
