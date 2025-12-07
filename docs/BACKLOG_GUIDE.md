# Backlog Manager & MCP Integration Guide

## Overview

The Enhanced Resume Generation System now includes a comprehensive task management platform with AI agent integration through the Model Context Protocol (MCP). This transforms the system from a simple resume generator into a full-featured project management tool.

## Features

### Task Management
- **CRUD Operations**: Create, read, update, and delete tasks
- **Git-Based Storage**: All tasks stored as markdown files with version control
- **Status Workflow**: TODO → IN_PROGRESS → DONE (with BLOCKED support)
- **Priority System**: LOW, MEDIUM, HIGH, CRITICAL
- **Dependency Management**: Task dependencies with circular dependency detection
- **Tag System**: Flexible task categorization
- **Time Tracking**: Estimated vs actual hours

### MCP Server Integration
- **AI Agent Communication**: Standard MCP protocol for agent integration
- **Resume-Specific Tools**: Job matching, resume generation via MCP
- **Real-time Updates**: Agents can update task status and progress
- **Multi-Agent Support**: Multiple agents can work concurrently

### CLI Interface
- **Unified Commands**: All task operations accessible via CLI
- **Filtering & Search**: Find tasks by status, priority, assignee, tags
- **Statistics**: Task metrics and reporting

## Installation

No additional dependencies required beyond existing requirements.txt.

## Quick Start

### Creating Tasks

```bash
# Create a simple task
python3 main.py backlog create "Update resume template" \
    --priority high \
    --tags "resume,template" \
    --assignee "agent-claude"

# Create a task with due date and estimated hours
python3 main.py backlog create "Generate resume for Software Engineer position" \
    --description "Create tailored resume for TechCorp position" \
    --priority critical \
    --tags "resume-generation,urgent" \
    --due-date "2025-11-01" \
    --estimated-hours 2.5 \
    --assignee "agent-claude"
```

### Creating Job Profile Tasks from Job Descriptions

```bash
# Ingest a PDF job description and create a linked backlog task
python3 main.py backlog create \
    --job-description "/path/to/job-descriptions/acme_staff_data_scientist.pdf" \
    --company "Acme Corp" \
    --role "Staff Data Scientist" \
    --assignee "agent-claude" \
    --tags "profiles,priority" \
    --estimated-hours 3
```

The CLI copies the PDF into `workspace/backlog/job_descriptions/`, extracts a summary, and stores the link inside the task metadata. The generated task automatically receives the `job-profile` tag and a structured metadata block containing the company, role, and job description summary.

### Listing Tasks

```bash
# List all tasks
python3 main.py backlog list

# Filter by status
python3 main.py backlog list --status in-progress

# Filter by assignee
python3 main.py backlog list --assignee agent-claude

# Filter by priority
python3 main.py backlog list --priority high

# Filter by tags
python3 main.py backlog list --tags "resume-generation,urgent"

# Combine filters
python3 main.py backlog list --status todo --priority high --assignee agent-claude
```

### Viewing Task Details

```bash
# Show detailed task information
python3 main.py backlog show --task-id TASK-20251027115959-a1b2c3d4
```

### Updating Tasks

```bash
# Update task status
python3 main.py backlog update --task-id TASK-123 --status in-progress

# Update priority
python3 main.py backlog update --task-id TASK-123 --priority critical

# Update assignee
python3 main.py backlog update --task-id TASK-123 --assignee agent-gemini

# Update multiple fields
python3 main.py backlog update --task-id TASK-123 \
    --status done \
    --priority medium \
    --description "Updated description"
```

### Task Workflow Commands

```bash
# Start working on a task (changes status to in-progress)
python3 main.py backlog start --task-id TASK-123 --assignee agent-claude

# Complete a task (changes status to done)
python3 main.py backlog complete --task-id TASK-123 \
    --score 86 \
    --strengths "python,mlops" \
    --gaps "leadership" \
    --completion-notes "Custom resume exceeding threshold"

# Assign a task to someone
python3 main.py backlog assign --task-id TASK-123 --assignee agent-gemini
```

Completion metadata is merged into the task file, recording match scores, strengths, and gaps under the `job_profile.metrics` section alongside the status history.

### Managing Dependencies

```bash
# Add a dependency (TASK-124 depends on TASK-123)
python3 main.py backlog depends --task-id TASK-124 --depends-on TASK-123

# The system will prevent starting TASK-124 until TASK-123 is completed
# Circular dependencies are automatically detected and prevented
```

### Deleting Tasks

```bash
# Delete a task
python3 main.py backlog delete --task-id TASK-123
```

### Task Statistics

```bash
# View task statistics
python3 main.py backlog stats
```

Output example:
```
Task Statistics:
============================================================
Total Tasks: 15

By Status:
  todo: 5
  in-progress: 3
  done: 6
  blocked: 1

By Priority:
  low: 2
  medium: 7
  high: 4
  critical: 2

By Assignee:
  agent-claude: 8
  agent-gemini: 5
  Unassigned: 2

Time Tracking:
  Total Estimated Hours: 42.5
  Total Actual Hours: 28.3
```

## MCP Server Integration

### Starting the MCP Server

```python
from mcp.server import ResumeGenerationMCPServer

# Initialize MCP server
server = ResumeGenerationMCPServer(workspace_dir="workspace")

# Get available tools
tools = server.get_available_tools()

# Call a tool directly
result = server.call_tool("create_task",
    title="Generate resume for Senior Developer",
    priority="high",
    assignee="agent-claude"
)
```

### Available MCP Tools

#### Task Management Tools

1. **create_task**: Create a new task
2. **get_task**: Get task details by ID
3. **update_task**: Update task properties
4. **list_tasks**: List tasks with filtering
5. **add_dependency**: Add task dependency
6. **start_task**: Start working on a task
7. **complete_task**: Mark task as completed
8. **get_task_statistics**: Get task statistics

#### Resume-Specific Tools

1. **create_resume_task**: Create a resume generation task with metadata
2. **generate_resume**: Generate personalized resume
3. **analyze_job_match**: Analyze job-person fit

### Using MCP with AI Agents

```python
import mcp
from mcp.server import ResumeGenerationMCPServer

# Initialize server
server = ResumeGenerationMCPServer()

# Agent workflow example
# 1. Create a resume generation task
task_result = server.call_tool("create_resume_task",
    title="Generate Senior Developer Resume",
    job_description="Senior Python Developer at TechCorp...",
    profile_id="profile_123",
    priority="high"
)

task_id = task_result['task_id']

# 2. Agent starts working on the task
server.call_tool("start_task",
    task_id=task_id,
    assignee="agent-claude"
)

# 3. Agent updates progress
server.call_tool("update_task",
    task_id=task_id,
    status="in-progress",
    progress_notes="Analyzing job requirements..."
)

# 4. Agent generates the resume
resume_result = server.call_tool("generate_resume",
    task_id=task_id,
    job_description="Senior Python Developer at TechCorp...",
    profile_id="profile_123"
)

# 5. Agent completes the task
server.call_tool("complete_task",
    task_id=task_id
)
```

## File Structure

```
workspace/backlog/
├── tasks/                    # Individual task files
│   ├── TASK-123.md          # Task markdown files
│   ├── TASK-124.md
│   └── ...
├── templates/                # Task templates
└── backlog.md               # Backlog index (auto-generated)
```

## Task File Format

Each task is stored as a markdown file:

```markdown
# Task Title

**ID**: TASK-20251027115959-a1b2c3d4
**Status**: in-progress
**Priority**: high
**Assignee**: agent-claude
**Created**: 2025-10-27T11:59:59
**Updated**: 2025-10-27T12:30:00
**Due Date**: 2025-11-01
**Estimated Hours**: 2.5
**Actual Hours**: 1.2

## Tags
resume-generation, template-update, high-priority

## Dependencies
TASK-122, TASK-120

## Subtasks
TASK-123.1, TASK-123.2

## Description
Update the resume template to include new personal branding section
and improve ATS optimization features.

## Metadata
```json
{
  "job_description": "workspace/input/job_123.md",
  "profile_id": "profile_456",
  "resume_version": "v2.1"
}
```
```

## Best Practices

### Task Organization

1. **Use Descriptive Titles**: Make task titles clear and actionable
2. **Add Detailed Descriptions**: Include context and requirements
3. **Tag Appropriately**: Use consistent tags for easy filtering
4. **Set Priorities**: Align priorities with business value
5. **Estimate Time**: Provide realistic time estimates

### Dependency Management

1. **Minimize Dependencies**: Keep tasks as independent as possible
2. **Use Dependencies Wisely**: Only add when truly necessary
3. **Break Down Tasks**: Large tasks should be split into smaller subtasks
4. **Review Dependencies**: Regularly check for blocking tasks

### Agent Integration

1. **Clear Task Assignment**: Assign tasks to specific agents
2. **Update Progress**: Agents should regularly update task status
3. **Use Metadata**: Store agent-specific data in task metadata
4. **Handle Errors**: Implement error handling in agent workflows

## Integration with Resume Generation

### Workflow Example

```bash
# 1. Create a task for resume generation
python3 main.py backlog create "Generate resume for TechCorp position" \
    --priority high \
    --tags "resume-generation,techcorp" \
    --assignee "agent-claude" \
    --estimated-hours 3.0

# 2. List pending tasks
python3 main.py backlog list --status todo --assignee agent-claude

# 3. Agent starts the task
python3 main.py backlog start --task-id TASK-123 --assignee agent-claude

# 4. Generate resume using existing command
python3 main.py generate-resume --input-dir workspace/input --llm-provider claude

# 5. Mark task as complete
python3 main.py backlog complete --task-id TASK-123

# 6. View statistics
python3 main.py backlog stats
```

## Advanced Features

### Searching Tasks

```bash
# Search by title or description
python3 main.py backlog list  # Shows all tasks, can grep for keywords
```

### Exporting Tasks

```python
from cli.backlog_manager import BacklogManager
from pathlib import Path

manager = BacklogManager()
manager.export_tasks(Path("workspace/backlog/export.json"))
```

### Importing Tasks

```python
from cli.backlog_manager import BacklogManager
from pathlib import Path

manager = BacklogManager()
manager.import_tasks(Path("workspace/backlog/import.json"))
```

### Getting Blocked Tasks

```python
from cli.backlog_manager import BacklogManager

manager = BacklogManager()
blocked_tasks = manager.get_blocked_tasks()

for task in blocked_tasks:
    print(f"{task.task_id} is blocked by: {', '.join(task.dependencies)}")
```

### Getting Ready Tasks

```python
from cli.backlog_manager import BacklogManager

manager = BacklogManager()
ready_tasks = manager.get_ready_tasks()

for task in ready_tasks:
    print(f"{task.task_id}: {task.title}")
```

## Troubleshooting

### Common Issues

1. **Task Not Found**: Verify the task ID is correct
2. **Dependency Blocked**: Check that all dependencies are completed
3. **Circular Dependency**: Review dependency chain and remove cycles
4. **Permission Issues**: Ensure write access to workspace/backlog/

### Debug Mode

Enable debug logging in your logger configuration to see detailed task operations.

## Future Enhancements

Based on the ENHANCEMENT_PLAN.md, upcoming features include:

1. **Interactive TUI Mode**: Terminal-based task board
2. **Web UI**: Kanban board interface with drag-and-drop
3. **Workflow Automation**: Task templates and auto-assignment
4. **Analytics & Reporting**: Advanced metrics and visualizations
5. **Real-time Collaboration**: Multi-user task management

## Support

For issues or questions:
1. Check the ENHANCEMENT_PLAN.md for detailed architecture
2. Review the FAQ.md for common questions
3. Check task logs in workspace/backlog/ directory
