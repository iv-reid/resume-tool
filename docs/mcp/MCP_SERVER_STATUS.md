# MCP Server Status - iv-cvgen

## Status: ✓ Working

The iv-cvgen MCP server is fully functional and tested.

## Configuration

The server is configured in [claude_desktop_config.json](claude_desktop_config.json):

```json
{
  "mcpServers": {
    "iv-cvgen": {
      "command": "python",
      "args": ["-m", "mcp.server_stdio"],
      "cwd": "C:\\code\\gen-cv-main",
      "env": {
        "PYTHONPATH": "C:\\code\\gen-cv-main"
      }
    }
  }
}
```

## How to Enable in Claude Code

1. Copy the `claude_desktop_config.json` to your Claude Desktop config location (if not already there)
2. Restart Claude Code / VSCode completely
3. The tools will be available with the `mcp__iv_cvgen__` prefix

## Available Tools (25 total)

### Task Management (9 tools)
1. **create_task** - Create a new task in the backlog
2. **get_task** - Get a task by ID
3. **update_task** - Update task properties
4. **list_tasks** - List tasks with optional filtering
5. **add_dependency** - Add a dependency between tasks
6. **start_task** - Start working on a task
7. **complete_task** - Mark task as completed
8. **get_task_statistics** - Get task statistics and metrics
9. **get_task_instructions** - Get execution instructions for a specific task

### Resume Generation (3 tools)
10. **create_resume_task** - Create a new resume generation task
11. **generate_resume** - Generate a personalized resume
12. **analyze_job_match** - Analyze job-person fit and match score

### Templates & Instructions (2 tools)
13. **list_instruction_templates** - List all available instruction templates
14. **create_instruction_template** - Create a new instruction template

### Workspace & Files (3 tools)
15. **get_workspace_status** - Get current state of the workspace including files and tasks
16. **get_file_contents** - Read contents of any file in the workspace
17. **list_workspace_files** - List files in a workspace directory

### Quality & Validation (3 tools)
18. **get_processing_history** - Get processing history for a task including previous attempts
19. **validate_outputs** - Validate if task outputs meet quality criteria
20. **check_quality_standards** - Check if generated resume meets quality standards

### System & Diagnostics (5 tools)
21. **get_agent_capabilities** - Get information about available tools, commands, and capabilities
22. **get_system_info** - Get system information and configuration
23. **retry_failed_task** - Retry a failed task with optional parameters
24. **get_error_context** - Get detailed error information for a task
25. **suggest_fixes** - Get AI-suggested solutions for task errors

## Testing

Run the test script to verify the server:

```bash
python test_mcp_connection.py
```

Expected output:
```
✓ Server initialized
✓ Server has 25 tools available
✓ get_agent_capabilities responded successfully
✓ get_system_info responded successfully
✓ MCP Server is working correctly!
```

## Recent Fixes

- Fixed error handling in `mcp/server_stdio.py` to properly handle MCPMessage error format
- Updated error response conversion to use dictionary format instead of attribute access

## Server Implementation

- **Entry point**: [mcp/server_stdio.py](mcp/server_stdio.py)
- **Server logic**: [mcp/server.py](mcp/server.py)
- **Protocol definitions**: [mcp/protocol.py](mcp/protocol.py)

## Workspace Structure

The server operates on the workspace directory:
- **Location**: `c:\code\gen-cv-main\workspace`
- **Backlog**: `workspace/backlog/`
- **Instructions**: `workspace/backlog/instructions/`
