# MCP Agent Tools Reference

Complete reference for all MCP (Model Context Protocol) tools available for AI agents to interact with the iv-cvgen system.

## Table of Contents

- [Workspace & File Management](#workspace--file-management)
- [Task Management](#task-management)
- [Resume Generation](#resume-generation)
- [Validation & Quality](#validation--quality)
- [Agent Capabilities](#agent-capabilities)
- [Error Handling](#error-handling)
- [Instruction Management](#instruction-management)

---

## Workspace & File Management

### `get_workspace_status`

Get the current state of the workspace including files, tasks, and directories.

**Parameters:** None

**Returns:**
```json
{
  "workspace_root": "/path/to/workspace",
  "directories": {
    "input": {"exists": true, "file_count": 2, "total_size_kb": 145.2},
    "output": {"exists": true, "file_count": 1, "total_size_kb": 12.5},
    "temp": {"exists": true, "file_count": 0, "total_size_kb": 0},
    "reports": {"exists": true, "file_count": 1, "total_size_kb": 8.3},
    "backlog": {"exists": true, "file_count": 5, "total_size_kb": 25.1}
  },
  "task_summary": {
    "total_tasks": 5,
    "by_status": {"todo": 2, "in-progress": 1, "done": 2},
    "by_priority": {"high": 3, "medium": 2}
  },
  "file_counts": {
    "resumes_md": 1,
    "resumes_pdf": 1,
    "reports": 1
  }
}
```

**Use Cases:**
- Check workspace health before starting tasks
- Monitor progress across multiple tasks
- Verify directory structure
- Get file statistics

---

### `get_file_contents`

Read the contents of any file in the workspace.

**Parameters:**
- `file_path` (string, required): Relative path to file in workspace
- `encoding` (string, optional): File encoding (default: "utf-8")

**Returns:**
```json
{
  "success": true,
  "file_path": "input/job_description.md",
  "content": "# Senior Developer Position...",
  "size_bytes": 2048,
  "encoding": "utf-8"
}
```

**Security:** Only files within the workspace directory can be accessed.

---

### `list_workspace_files`

List files in a workspace directory with filtering.

**Parameters:**
- `directory` (string, optional): Directory path relative to workspace (default: "")
- `pattern` (string, optional): File pattern filter (e.g., "*.md", default: "*")
- `recursive` (boolean, optional): Recursively list files (default: false)

**Returns:**
```json
{
  "directory": "output",
  "pattern": "*.md",
  "recursive": false,
  "file_count": 3,
  "files": [
    {
      "path": "output/John_Doe_Resume.md",
      "name": "John_Doe_Resume.md",
      "size_bytes": 4096,
      "modified": 1698765432.0
    }
  ]
}
```

---

### `get_processing_history`

Get the processing history for a task including previous attempts.

**Parameters:**
- `task_id` (string, required): Task ID

**Returns:**
```json
{
  "task_id": "TASK-20251027-001",
  "created_at": "2025-10-27T10:00:00",
  "updated_at": "2025-10-27T10:30:00",
  "status_history": [
    {"status": "todo", "timestamp": "2025-10-27T10:00:00"},
    {"status": "in-progress", "timestamp": "2025-10-27T10:15:00"}
  ],
  "attempts": 1,
  "errors": [],
  "notes": ["Started processing", "Completed phase 1"]
}
```

---

## Task Management

### `create_task`

Create a new task in the backlog.

**Parameters:**
- `title` (string, required): Task title
- `description` (string, optional): Task description
- `priority` (string, optional): Priority level ["low", "medium", "high", "critical"]
- `assignee` (string, optional): Task assignee
- `tags` (array, optional): Task tags
- `estimated_hours` (number, optional): Estimated hours to complete

**Returns:** Task object with ID and metadata

---

### `get_task`

Get a task by ID.

**Parameters:**
- `task_id` (string, required): Task ID

**Returns:** Complete task object

---

### `update_task`

Update task properties.

**Parameters:**
- `task_id` (string, required): Task ID
- `status` (string, optional): New status
- `priority` (string, optional): New priority
- `assignee` (string, optional): New assignee
- `progress_notes` (string, optional): Progress notes

**Returns:** Update success status

---

### `list_tasks`

List tasks with optional filtering.

**Parameters:**
- `status` (string, optional): Filter by status
- `assignee` (string, optional): Filter by assignee
- `tags` (array, optional): Filter by tags

**Returns:**
```json
{
  "count": 5,
  "tasks": [/* array of task objects */]
}
```

---

### `start_task`

Start working on a task (changes status to "in-progress").

**Parameters:**
- `task_id` (string, required): Task ID
- `assignee` (string, optional): Task assignee

**Returns:** Success status

---

### `complete_task`

Mark a task as completed with optional metrics.

**Parameters:**
- `task_id` (string, required): Task ID
- `match_score` (number, optional): Final match score (0-100)
- `strengths` (array, optional): Aligned strengths/skills
- `gaps` (array, optional): Identified skill gaps
- `notes` (string, optional): Completion notes
- `actual_hours` (number, optional): Actual hours spent

**Returns:** Success status

---

### `add_dependency`

Add a dependency between tasks.

**Parameters:**
- `task_id` (string, required): Task ID
- `depends_on` (string, required): Dependency task ID

**Returns:** Success status

**Note:** Circular dependencies are automatically detected and prevented.

---

### `get_task_statistics`

Get task statistics and metrics across all tasks.

**Returns:**
```json
{
  "total": 10,
  "by_status": {"todo": 3, "in-progress": 2, "done": 5},
  "by_priority": {"low": 2, "medium": 5, "high": 3},
  "by_assignee": {"agent-claude": 6, "agent-cursor": 4},
  "total_estimated_hours": 42.5,
  "total_actual_hours": 38.2
}
```

---

## Resume Generation

### `create_resume_task`

Create a new resume generation task with job description.

**Parameters:**
- `title` (string, required): Task title
- `job_description` (string, required): Job description content or file path
- `profile_id` (string, required): Personal profile ID
- `priority` (string, optional): Task priority (default: "medium")

**Returns:** Task object with resume-specific metadata

---

### `generate_resume`

Generate a personalized resume (initiates the generation process).

**Parameters:**
- `task_id` (string, optional): Associated task ID
- `job_description` (string, required): Job description
- `profile_id` (string, required): Personal profile ID

**Returns:**
```json
{
  "success": true,
  "profile_id": "PROF-12345",
  "output_file": "workspace/output/John_Doe_Resume.md",
  "message": "Resume generation initiated"
}
```

---

### `analyze_job_match`

Analyze job-person fit and calculate match score.

**Parameters:**
- `job_description` (string, required): Job description
- `profile_id` (string, required): Personal profile ID

**Returns:**
```json
{
  "profile_id": "PROF-12345",
  "match_score": 85,
  "analysis": {
    "required_skills_match": 90,
    "preferred_skills_match": 75,
    "experience_level_match": 85,
    "leadership_fit": 80
  },
  "recommendation": "GO",
  "message": "Strong match for the position"
}
```

---

## Validation & Quality

### `validate_outputs`

Validate if task outputs meet quality criteria.

**Parameters:**
- `task_id` (string, required): Task ID

**Returns:**
```json
{
  "task_id": "TASK-001",
  "valid": true,
  "checks": [
    {
      "name": "output_files_exist",
      "passed": true,
      "details": "Found 1 MD files, 1 PDF files"
    },
    {
      "name": "reports_generated",
      "passed": true,
      "details": "Found 1 report files"
    }
  ],
  "warnings": [],
  "errors": []
}
```

---

### `check_quality_standards`

Check if generated resume meets quality standards.

**Parameters:**
- `file_path` (string, required): Path to resume file
- `checklist_type` (string, optional): Checklist type (default: "standard")

**Returns:**
```json
{
  "file_path": "output/resume.md",
  "checklist_type": "standard",
  "score": 8,
  "max_score": 8,
  "passed": true,
  "percentage": 100.0,
  "checks": [
    {"name": "has_epam_header", "passed": true, "description": "Has EPAM header"},
    {"name": "has_contact_info", "passed": true, "description": "Has contact information"}
    /* ... more checks ... */
  ]
}
```

---

## Agent Capabilities

### `get_agent_capabilities`

Get information about available tools, commands, and capabilities.

**Parameters:** None

**Returns:**
```json
{
  "total_tools": 25,
  "categories": {
    "task_management": 8,
    "resume_generation": 3,
    "workspace": 4,
    "validation": 2,
    "agent": 2,
    "error_handling": 3
  },
  "tools": [/* array of all tool definitions */],
  "llm_providers": ["cursor", "claude", "gemini", "codex"],
  "supported_formats": {
    "input": [".txt", ".md", ".pdf", ".docx"],
    "output": [".md", ".pdf"]
  }
}
```

**Use Cases:**
- Agent self-discovery
- Dynamic tool selection
- Capability negotiation

---

### `get_system_info`

Get system information and configuration.

**Parameters:** None

**Returns:**
```json
{
  "python_version": "3.11.0",
  "platform": "Windows-10",
  "workspace_root": "C:/code/gen-cv-main/workspace",
  "mcp_server_version": "1.0.0",
  "features": {
    "task_management": true,
    "resume_generation": true,
    "llm_integration": true,
    "mcp_support": true,
    "web_viewer": true,
    "batch_processing": true
  }
}
```

---

## Error Handling

### `retry_failed_task`

Retry a failed task with optional parameters.

**Parameters:**
- `task_id` (string, required): Task ID
- `max_retries` (number, optional): Maximum retry attempts (default: 3)
- `reset_state` (boolean, optional): Reset task state before retry (default: false)

**Returns:**
```json
{
  "success": true,
  "task_id": "TASK-001",
  "message": "Task queued for retry (attempt 2/3)",
  "attempts": 2,
  "max_retries": 3
}
```

---

### `get_error_context`

Get detailed error information for a task.

**Parameters:**
- `task_id` (string, required): Task ID

**Returns:**
```json
{
  "task_id": "TASK-001",
  "status": "blocked",
  "errors": ["File not found: input/cv.pdf"],
  "warnings": ["Low match score"],
  "last_error": "File not found: input/cv.pdf",
  "attempts": 2,
  "retry_history": [
    {"attempt": 1, "timestamp": "2025-10-27T10:00:00"},
    {"attempt": 2, "timestamp": "2025-10-27T10:15:00"}
  ],
  "stack_trace": null,
  "context": {
    "priority": "high",
    "assignee": "agent-claude",
    "dependencies": [],
    "estimated_hours": 2.0,
    "actual_hours": 0.5
  }
}
```

---

### `suggest_fixes`

Get AI-suggested solutions for task errors.

**Parameters:**
- `task_id` (string, required): Task ID

**Returns:**
```json
{
  "task_id": "TASK-001",
  "suggestions_count": 1,
  "suggestions": [
    {
      "type": "file_missing",
      "priority": "high",
      "suggestion": "Ensure input files are placed in workspace/input/ directory",
      "actions": [
        "Check file path",
        "Verify file exists",
        "Check file permissions"
      ]
    }
  ],
  "recommended_action": "Ensure input files are placed in workspace/input/ directory"
}
```

---

## Instruction Management

### `get_task_instructions`

Get execution instructions for a specific task.

**Parameters:**
- `task_id` (string, required): Task ID

**Returns:** Markdown-formatted instructions with complete workflow

---

### `list_instruction_templates`

List all available instruction templates.

**Parameters:** None

**Returns:**
```json
{
  "count": 3,
  "templates": [
    {
      "name": "resume_generation",
      "version": "1.0.0",
      "path": "templates/resume_generation.md"
    }
  ]
}
```

---

### `create_instruction_template`

Create a new instruction template.

**Parameters:**
- `template_name` (string, required): Template name
- `content` (string, required): Template content (markdown)
- `version` (string, optional): Template version (default: "1.0.0")

**Returns:**
```json
{
  "success": true,
  "template_name": "custom_workflow",
  "version": "1.0.0"
}
```

---

## Agent Workflow Example

Here's a typical agent workflow using these tools:

```python
# 1. Discover capabilities
capabilities = mcp.call_tool("get_agent_capabilities")

# 2. Check workspace status
status = mcp.call_tool("get_workspace_status")

# 3. Create a task
task = mcp.call_tool("create_resume_task",
    title="Generate resume for TechCorp",
    job_description="path/to/job.pdf",
    profile_id="PROF-001",
    priority="high"
)

# 4. Start the task
mcp.call_tool("start_task",
    task_id=task['task_id'],
    assignee="agent-claude"
)

# 5. Generate the resume
result = mcp.call_tool("generate_resume",
    task_id=task['task_id'],
    job_description="...",
    profile_id="PROF-001"
)

# 6. Validate outputs
validation = mcp.call_tool("validate_outputs",
    task_id=task['task_id']
)

# 7. Check quality
quality = mcp.call_tool("check_quality_standards",
    file_path=result['output_file']
)

# 8. Complete the task
mcp.call_tool("complete_task",
    task_id=task['task_id'],
    match_score=85,
    strengths=["python", "aws"],
    gaps=["rust"]
)
```

## Error Handling Best Practices

```python
# Handle errors gracefully
try:
    result = mcp.call_tool("generate_resume", ...)
except Exception as e:
    # Get error context
    context = mcp.call_tool("get_error_context",
        task_id=task['task_id']
    )

    # Get fix suggestions
    suggestions = mcp.call_tool("suggest_fixes",
        task_id=task['task_id']
    )

    # Retry with recommendations applied
    if context['attempts'] < 3:
        mcp.call_tool("retry_failed_task",
            task_id=task['task_id'],
            max_retries=3,
            reset_state=True
        )
```

---

## Integration with iv-cvgen CLI

All MCP tools can also be accessed via the CLI:

```bash
# Get workspace status
iv-cvgen mcp-call get_workspace_status

# Create a task
iv-cvgen backlog create "Generate resume" --priority high

# Check quality
iv-cvgen mcp-call check_quality_standards \
    --file-path output/resume.md
```

---

## Security & Sandboxing

- **Workspace Isolation**: All file operations are restricted to the workspace directory
- **Path Validation**: Attempts to access files outside workspace are blocked
- **Error Handling**: All errors are captured and returned in structured format
- **Retry Limits**: Maximum retry attempts prevent infinite loops

---

## Performance Considerations

- **Parallel Processing**: Multiple tools can be called concurrently
- **Batch Operations**: Use task lists for bulk operations
- **Caching**: Workspace status and file listings are efficiently cached
- **Lazy Loading**: Instructions and templates are loaded on-demand

---

## Version History

- **1.0.0** (2025-10-27): Initial release with 25+ agent tools
  - Workspace & file management
  - Task management with dependencies
  - Resume generation & validation
  - Error handling & retry mechanisms
  - Agent capability discovery
