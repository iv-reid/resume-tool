# MCP Quick Start Guide

## ✅ Current Status

Your `iv-cvgen-mcp` server is **fully operational and globally available**!

```bash
$ claude mcp list
iv-cvgen: iv-cvgen-mcp  - ✓ Connected
```

## How to Use MCP Tools in Claude Code

### 1. Restart Claude Code

The MCP server is configured globally in `~/.claude.json`. To activate it:

```bash
# Exit and restart Claude Code
# Or start a new session
claude
```

### 2. Check Available Tools

After restart, you'll have access to 17+ tools. They're not visible in the tool list I showed you earlier because I'm running in an older session. In your new session, you'll see them!

### 3. Using MCP Tools

MCP tools are prefixed with `mcp__`. For example:

```
# Create a task
Please use mcp__create_task to create a new task for the Atlassian job

# List tasks
Show me all tasks using mcp__list_tasks

# Get workspace status
Use mcp__get_workspace_status to show me the current workspace
```

## Available Commands

### Task Management
- **mcp__create_task** - Create a new task with title, description, priority
- **mcp__list_tasks** - List all tasks (can filter by status, assignee, tags)
- **mcp__get_task** - Get details of a specific task
- **mcp__update_task** - Update task status, priority, or notes
- **mcp__start_task** - Mark a task as in-progress
- **mcp__complete_task** - Mark a task as completed with results
- **mcp__get_task_statistics** - Get overall task metrics

### Resume Generation
- **mcp__create_resume_task** - Create a task for resume generation
- **mcp__generate_resume** - Generate a resume for a job and profile
- **mcp__analyze_job_match** - Analyze fit between job and profile

### Workspace
- **mcp__get_workspace_status** - See all workspace files and tasks
- **mcp__list_workspace_files** - List files in workspace directory
- **mcp__get_file_contents** - Read a file from workspace

### Instructions
- **mcp__get_task_instructions** - Get detailed instructions for a task
- **mcp__list_instruction_templates** - See all available templates

### Validation
- **mcp__validate_outputs** - Check if task outputs meet quality standards
- **mcp__get_agent_capabilities** - List all available capabilities
- **mcp__get_system_info** - Get system and configuration info

### Template Management
- **mcp__list_resume_templates** - List all available resume templates
- **mcp__get_resume_template** - Get a specific template's content
- **mcp__get_template_guide** - Get template selection guide
- **mcp__get_llm_template_instructions** - Get LLM instructions for templates

### Profile Data
- **mcp__list_profile_data_files** - List all profile data files
- **mcp__get_profile_data** - Get specific profile data content
- **mcp__search_profile_data** - Search across all profile data

## Example Usage

### Creating a Resume Task

```
I need to apply for a Senior Software Engineer position at Google.
Please use mcp__create_task to create a new task with:
- Title: "Resume for Google Senior SWE"
- Description: "Generate tailored resume for Google L5 position"
- Priority: "high"
- Tags: ["google", "resume", "senior-swe"]
```

### Checking Task Status

```
Show me all my in-progress tasks using mcp__list_tasks with status filter
```

### Generating a Resume

```
Use mcp__generate_resume to create a resume for:
- Job description: [paste job description]
- Profile ID: "john_doe_senior_engineer"
```

## Architecture Overview

```
┌─────────────────────────────────────────┐
│         Claude Code (Terminal)          │
│                                         │
│  MCP Client → ~/.claude.json config     │
└────────────────┬────────────────────────┘
                 │
                 │ stdio protocol
                 │ (JSON-RPC)
                 ▼
┌─────────────────────────────────────────┐
│        iv-cvgen-mcp (FastMCP)           │
│                                         │
│  • Global command (works anywhere)      │
│  • Official MCP protocol                │
│  • 17+ tools for CV generation          │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│     Your CV Generation System           │
│                                         │
│  • BacklogManager                       │
│  • InstructionManager                   │
│  • Resume Generator                     │
│  • Workspace (./workspace/)             │
└─────────────────────────────────────────┘
```

## Troubleshooting

### MCP Server Not Connected

```bash
# Check status
claude mcp list

# If not connected, try:
claude mcp remove iv-cvgen -s user
claude mcp add --scope user iv-cvgen iv-cvgen-mcp

# Verify installation
iv-cvgen-mcp  # Should start (press Ctrl+C to exit)
```

### Tools Not Showing

1. Make sure you've restarted Claude Code after configuration
2. Check the server is connected: `claude mcp list`
3. Try in a new conversation session

### Server Errors

Check logs:
```bash
# Run server manually to see errors
iv-cvgen-mcp

# Check workspace directory exists
ls ./workspace/
```

## Benefits

✅ **Global Access** - Works from any directory you open in Claude Code
✅ **No Setup Per Project** - Configured once in user scope
✅ **Official Protocol** - Fully compatible with Claude Code
✅ **Rich Functionality** - 17+ specialized tools for CV generation
✅ **Persistent State** - Tasks and workspace managed centrally

## Next Steps

1. **Restart Claude Code** to activate the MCP tools
2. **Try creating a task** using `mcp__create_task`
3. **Explore the workspace** with `mcp__get_workspace_status`
4. **Generate your first resume** with `mcp__generate_resume`

Enjoy your globally-available CV generation MCP server! 🎉
