# Quick Start: Using the iv-cvgen MCP Server

## Current Status

✓ **MCP Server is fully functional and tested**

The iv-cvgen MCP server provides 25 tools for resume generation, task management, and workflow automation.

## How to Use

### Option 1: Use via Claude Code (Recommended)

1. **Restart Claude Code/VSCode** - The MCP server configuration is already set up in this project
2. **Verify connection** - Run `claude mcp list` to see the server status
3. **Access tools** - Once connected, tools will be available with the `mcp__iv_cvgen__` prefix

### Option 2: Test the Server Manually

```bash
# Run the test script
python test_mcp_connection.py

# Or start the server manually for debugging
python start_mcp_server.py
```

## Example Usage (Once Connected in Claude Code)

### Create a Resume Generation Task

```
Please use the MCP tool to create a resume task for the Senior Python Developer position
```

This will call: `mcp__iv_cvgen__create_resume_task`

### Analyze Job Match

```
Analyze how well my profile matches this job description
```

This will call: `mcp__iv_cvgen__analyze_job_match`

### Generate a Resume

```
Generate a personalized resume for task ID xyz
```

This will call: `mcp__iv_cvgen__generate_resume`

## All Available Tools

Run this to see all 25 tools:
```bash
python -c "from mcp.server import ResumeGenerationMCPServer; server = ResumeGenerationMCPServer(); print('\n'.join([t['name'] + ': ' + t['description'] for t in server.get_available_tools()]))"
```

### Quick Tool Reference

**Task Management**: create_task, get_task, update_task, list_tasks, add_dependency, start_task, complete_task, get_task_statistics, get_task_instructions

**Resume Generation**: create_resume_task, generate_resume, analyze_job_match

**Workspace**: get_workspace_status, get_file_contents, list_workspace_files

**Quality**: validate_outputs, check_quality_standards, get_processing_history

**System**: get_agent_capabilities, get_system_info, retry_failed_task, get_error_context, suggest_fixes

**Templates**: list_instruction_templates, create_instruction_template

## Troubleshooting

### Server shows "Failed to connect"
- **Solution**: Restart Claude Code/VSCode. The MCP connection is established on startup.

### Tools not appearing
1. Check configuration: `claude mcp list`
2. Verify Python environment: `python -m mcp.server_stdio` (should start without errors)
3. Check [MCP_SERVER_STATUS.md](MCP_SERVER_STATUS.md) for more details

### Test the server
```bash
python test_mcp_connection.py
```

Expected output should show:
- ✓ Server initialized
- ✓ Server has 25 tools available
- ✓ All tests passing

## Configuration Files

- **MCP Config**: [claude_desktop_config.json](claude_desktop_config.json)
- **Server Entry**: [mcp/server_stdio.py](mcp/server_stdio.py)
- **Server Logic**: [mcp/server.py](mcp/server.py)

## Next Steps

1. **Restart Claude Code** to establish the MCP connection
2. **Try a simple command** like "List available MCP tools"
3. **Create your first resume task** using the MCP tools

For more details, see [MCP_SERVER_STATUS.md](MCP_SERVER_STATUS.md)
