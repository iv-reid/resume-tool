# Complete MCP Setup Guide for AI Agents

This guide provides comprehensive instructions for setting up the iv-cvgen MCP server with various AI agent platforms.

## Supported Platforms

- [Claude Desktop](README_MCP_CLAUDE.md) - Anthropic's Claude
- [Codex Desktop](README_MCP_CODEX.md) - OpenAI's Codex
- [Gemini Desktop](README_MCP_GEMINI.md) - Google's Gemini
- [Cursor Desktop](README_MCP_CURSOR.md) - Cursor IDE

## Quick Start

Choose your platform and follow the 3-step setup:

### Claude Desktop
```bash
# 1. Copy config file
cp claude_desktop_config.json "%APPDATA%\Claude\claude_desktop_config.json"

# 2. Edit the paths in the config file
# 3. Restart Claude Desktop
```

### Codex Desktop
```bash
# 1. Copy config file
cp codex_desktop_config.json "%APPDATA%\Codex\codex_desktop_config.json"

# 2. Edit the paths in the config file
# 3. Restart Codex Desktop
```

### Gemini Desktop
```bash
# 1. Copy config file
cp gemini_desktop_config.json "%APPDATA%\Gemini\gemini_desktop_config.json"

# 2. Edit the paths in the config file
# 3. Restart Gemini Desktop
```

### Cursor Desktop
```bash
# 1. Copy config file
cp cursor_desktop_config.json "%APPDATA%\Cursor\cursor_desktop_config.json"

# 2. Edit the paths in the config file
# 3. Restart Cursor Desktop
```

## Configuration Details

### Required Configuration

Each platform requires the same basic MCP server configuration:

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

### Platform-Specific Paths

**Windows:**
- Claude: `%APPDATA%\Claude\claude_desktop_config.json`
- Codex: `%APPDATA%\Codex\codex_desktop_config.json`
- Gemini: `%APPDATA%\Gemini\gemini_desktop_config.json`
- Cursor: `%APPDATA%\Cursor\cursor_desktop_config.json`

**macOS:**
- Claude: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Codex: `~/Library/Application Support/Codex/codex_desktop_config.json`
- Gemini: `~/Library/Application Support/Gemini/gemini_desktop_config.json`
- Cursor: `~/Library/Application Support/Cursor/cursor_desktop_config.json`

**Linux:**
- Claude: `~/.config/Claude/claude_desktop_config.json`
- Codex: `~/.config/Codex/codex_desktop_config.json`
- Gemini: `~/.config/Gemini/gemini_desktop_config.json`
- Cursor: `~/.config/Cursor/cursor_desktop_config.json`

## Prerequisites

### System Requirements

1. **Python 3.11+** installed and in PATH
2. **iv-cvgen package** installed: `pip install -e .`
3. **AI Desktop Application** (Claude, Codex, Gemini, or Cursor)
4. **System Dependencies** (Pandoc, Node.js) - see [INSTALLATION.md](INSTALLATION.md)

### Verify Installation

```bash
# Check Python version
python --version

# Check iv-cvgen installation
pip show iv-cvgen

# Test MCP server
python test_mcp_stdio.py
```

## Available MCP Tools

Once connected, your AI agent will have access to 25 MCP tools:

### Task Management Tools
- `create_task` - Create a new task
- `get_task` - Get task details
- `update_task` - Update task properties
- `list_tasks` - List tasks with filtering
- `start_task` - Start working on a task
- `complete_task` - Mark task as completed
- `get_task_statistics` - Get task statistics

### Resume Generation Tools
- `create_resume_task` - Create resume generation task
- `generate_resume` - Generate personalized resume
- `analyze_job_match` - Analyze job-person fit

### File Management Tools
- `get_workspace_status` - Get workspace status
- `read_file` - Read file contents
- `list_files` - List files in directory
- `validate_outputs` - Validate generated outputs

### Instruction Management Tools
- `get_task_instructions` - Get execution instructions
- `list_instruction_templates` - List available templates
- `create_instruction_template` - Create new template

### Error Handling Tools
- `get_error_context` - Get detailed error information
- `suggest_fixes` - Get AI-suggested solutions
- `retry_failed_task` - Retry task with fixes

## Testing Your Setup

### Basic Test
Ask your AI agent:
```
Can you check my workspace status using MCP?
```

### Advanced Test
```
What MCP tools do you have available?
```

### Full Workflow Test
```
Create a resume generation task for a Senior Python Developer position at TechCorp
```

## Troubleshooting

### Common Issues

**1. "MCP server not responding"**
- Verify Python is in PATH
- Check the `cwd` path in config
- Ensure iv-cvgen is installed
- Restart the AI desktop application

**2. "Module not found"**
- Add PYTHONPATH to config:
```json
"env": {
  "PYTHONPATH": "C:\\code\\gen-cv-main"
}
```

**3. "Permission denied"**
- Check file permissions
- Ensure the config directory exists
- Run as administrator if needed

**4. "Invalid JSON"**
- Validate JSON syntax
- Check for missing commas or brackets
- Use a JSON validator

### Debug Steps

1. **Test MCP Server Manually**
```bash
python test_mcp_stdio.py
```

2. **Check AI Desktop Logs**
- Look for MCP-related errors
- Check connection status
- Verify server startup

3. **Validate Configuration**
```bash
# Check if config file exists
ls "%APPDATA%\Claude\claude_desktop_config.json"

# Validate JSON syntax
python -m json.tool "%APPDATA%\Claude\claude_desktop_config.json"
```

## Advanced Configuration

### Multiple MCP Servers

You can run multiple MCP servers simultaneously:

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
    },
    "other-tool": {
      "command": "python",
      "args": ["-m", "other.server"],
      "cwd": "C:\\other\\tool"
    }
  }
}
```

### Custom Environment Variables

```json
{
  "mcpServers": {
    "iv-cvgen": {
      "command": "python",
      "args": ["-m", "mcp.server_stdio"],
      "cwd": "C:\\code\\gen-cv-main",
      "env": {
        "PYTHONPATH": "C:\\code\\gen-cv-main",
        "DEBUG": "true",
        "LOG_LEVEL": "debug"
      }
    }
  }
}
```

## Security Considerations

### File Permissions
- Ensure config files are not world-readable
- Use appropriate file permissions (600 on Unix)
- Keep sensitive paths out of logs

### Network Security
- MCP servers run locally by default
- No external network access required
- All communication is local stdio

### Data Privacy
- All processing happens locally
- No data sent to external services
- Workspace files remain on your machine

## Performance Optimization

### Resource Usage
- MCP servers are lightweight
- Minimal memory footprint
- Fast startup and response times

### Scaling
- Each AI agent can run independently
- Multiple agents can work simultaneously
- Docker support for production deployment

## Support and Resources

### Documentation
- [README.md](README.md) - Main documentation
- [INSTALLATION.md](INSTALLATION.md) - Installation guide
- [QUICKSTART.md](QUICKSTART.md) - Quick start guide

### Platform-Specific Guides
- [README_MCP_CLAUDE.md](README_MCP_CLAUDE.md) - Claude setup
- [README_MCP_CODEX.md](README_MCP_CODEX.md) - Codex setup
- [README_MCP_GEMINI.md](README_MCP_GEMINI.md) - Gemini setup
- [README_MCP_CURSOR.md](README_MCP_CURSOR.md) - Cursor setup

### Getting Help
1. Run `python test_mcp_stdio.py` to verify setup
2. Check AI desktop application logs
3. Review this guide for troubleshooting steps
4. Check the main README for additional resources

## What's Next?

Once your AI agent is connected:

1. **Explore the Tools** - Try different MCP tools
2. **Create Tasks** - Start with simple resume generation tasks
3. **Automate Workflows** - Set up complex multi-step processes
4. **Scale Up** - Use Docker for production deployment

Enjoy autonomous CV generation with your AI agent! 🚀