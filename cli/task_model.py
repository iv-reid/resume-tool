"""
Task Data Model for Backlog Manager
Defines the Task entity with all its attributes and metadata.
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum
import json


class TaskStatus(Enum):
    """Task status enumeration."""
    TODO = "todo"
    IN_PROGRESS = "in-progress"
    DONE = "done"
    BLOCKED = "blocked"


class TaskPriority(Enum):
    """Task priority enumeration."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class Task:
    """
    Task entity representing a single task in the backlog.

    Attributes:
        task_id: Unique task identifier (e.g., TASK-123)
        title: Task title/summary
        description: Detailed task description
        status: Current task status
        priority: Task priority level
        assignee: Person/agent assigned to the task
        tags: List of tags for categorization
        dependencies: List of task IDs this task depends on
        subtasks: List of subtask IDs
        created_at: Task creation timestamp
        updated_at: Last update timestamp
        due_date: Optional due date
        estimated_hours: Estimated time to complete (hours)
        actual_hours: Actual time spent (hours)
        estimated_token_cost: Estimated cost in tokens before task starts
        actual_token_cost: Actual cost in tokens after task completion
        metadata: Custom fields for task-specific data
    """
    task_id: str
    title: str
    description: str = ""
    status: TaskStatus = TaskStatus.TODO
    priority: TaskPriority = TaskPriority.MEDIUM
    assignee: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    subtasks: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    due_date: Optional[datetime] = None
    estimated_hours: float = 0.0
    actual_hours: float = 0.0
    estimated_token_cost: int = 0
    actual_token_cost: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        """Convert string values to enums if needed."""
        if isinstance(self.status, str):
            self.status = TaskStatus(self.status)
        if isinstance(self.priority, str):
            self.priority = TaskPriority(self.priority)
        if isinstance(self.created_at, str):
            self.created_at = datetime.fromisoformat(self.created_at)
        if isinstance(self.updated_at, str):
            self.updated_at = datetime.fromisoformat(self.updated_at)
        if isinstance(self.due_date, str) and self.due_date:
            self.due_date = datetime.fromisoformat(self.due_date)

    def to_dict(self) -> Dict[str, Any]:
        """Convert task to dictionary format."""
        data = asdict(self)
        # Convert enums to strings
        data['status'] = self.status.value
        data['priority'] = self.priority.value
        # Convert datetimes to ISO format
        data['created_at'] = self.created_at.isoformat()
        data['updated_at'] = self.updated_at.isoformat()
        data['due_date'] = self.due_date.isoformat() if self.due_date else None
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Task':
        """Create task from dictionary format."""
        return cls(**data)

    def to_json(self) -> str:
        """Convert task to JSON string."""
        return json.dumps(self.to_dict(), indent=2)

    @classmethod
    def from_json(cls, json_str: str) -> 'Task':
        """Create task from JSON string."""
        data = json.loads(json_str)
        return cls.from_dict(data)

    def to_markdown(self) -> str:
        """
        Convert task to markdown format for file storage.

        Returns:
            Markdown-formatted string representation of the task
        """
        md = f"# {self.title}\n\n"
        md += f"**ID**: {self.task_id}\n"
        md += f"**Status**: {self.status.value}\n"
        md += f"**Priority**: {self.priority.value}\n"
        md += f"**Assignee**: {self.assignee or 'Unassigned'}\n"
        md += f"**Created**: {self.created_at.isoformat()}\n"
        md += f"**Updated**: {self.updated_at.isoformat()}\n"

        if self.due_date:
            md += f"**Due Date**: {self.due_date.date().isoformat()}\n"

        md += f"**Estimated Hours**: {self.estimated_hours}\n"
        md += f"**Actual Hours**: {self.actual_hours}\n"
        md += f"**Estimated Token Cost**: {self.estimated_token_cost}\n"
        md += f"**Actual Token Cost**: {self.actual_token_cost}\n\n"

        if self.tags:
            md += f"## Tags\n{', '.join(self.tags)}\n\n"

        if self.dependencies:
            md += f"## Dependencies\n{', '.join(self.dependencies)}\n\n"

        if self.subtasks:
            md += f"## Subtasks\n{', '.join(self.subtasks)}\n\n"

        md += f"## Description\n{self.description}\n\n"

        if self.metadata:
            md += "## Metadata\n```json\n"
            md += json.dumps(self.metadata, indent=2)
            md += "\n```\n"

        return md

    @classmethod
    def from_markdown(cls, md_content: str) -> 'Task':
        """
        Parse task from markdown format.

        Args:
            md_content: Markdown-formatted task content

        Returns:
            Task instance parsed from markdown
        """
        import re

        # Extract title (first heading)
        title_match = re.search(r'^#\s+(.+)$', md_content, re.MULTILINE)
        title = title_match.group(1) if title_match else "Untitled Task"

        # Extract fields
        def extract_field(field_name: str, default: Any = None) -> Any:
            pattern = rf'\*\*{field_name}\*\*:\s*(.+)$'
            match = re.search(pattern, md_content, re.MULTILINE)
            return match.group(1).strip() if match else default

        task_id = extract_field("ID", "TASK-000")
        status = extract_field("Status", "todo")
        priority = extract_field("Priority", "medium")
        assignee = extract_field("Assignee", None)
        if assignee == "Unassigned":
            assignee = None

        created_at_str = extract_field("Created")
        updated_at_str = extract_field("Updated")
        due_date_str = extract_field("Due Date")
        estimated_hours = float(extract_field("Estimated Hours", 0.0))
        actual_hours = float(extract_field("Actual Hours", 0.0))
        estimated_token_cost = int(extract_field("Estimated Token Cost", 0))
        actual_token_cost = int(extract_field("Actual Token Cost", 0))

        # Extract tags
        tags_match = re.search(r'##\s+Tags\s*\n(.+)(?:\n|$)', md_content)
        tags = [tag.strip() for tag in tags_match.group(1).split(',')] if tags_match else []

        # Extract dependencies
        deps_match = re.search(r'##\s+Dependencies\s*\n(.+)(?:\n|$)', md_content)
        dependencies = [dep.strip() for dep in deps_match.group(1).split(',')] if deps_match else []

        # Extract subtasks
        subtasks_match = re.search(r'##\s+Subtasks\s*\n(.+)(?:\n|$)', md_content)
        subtasks = [st.strip() for st in subtasks_match.group(1).split(',')] if subtasks_match else []

        # Extract description
        desc_match = re.search(r'##\s+Description\s*\n(.+?)(?:##|$)', md_content, re.DOTALL)
        description = desc_match.group(1).strip() if desc_match else ""

        # Extract metadata
        metadata = {}
        metadata_match = re.search(r'##\s+Metadata\s*\n```json\s*\n(.+?)\n```', md_content, re.DOTALL)
        if metadata_match:
            metadata = json.loads(metadata_match.group(1))

        return cls(
            task_id=task_id,
            title=title,
            description=description,
            status=status,
            priority=priority,
            assignee=assignee,
            tags=tags,
            dependencies=dependencies,
            subtasks=subtasks,
            created_at=created_at_str,
            updated_at=updated_at_str,
            due_date=due_date_str,
            estimated_hours=estimated_hours,
            actual_hours=actual_hours,
            estimated_token_cost=estimated_token_cost,
            actual_token_cost=actual_token_cost,
            metadata=metadata
        )

    def update(self, **kwargs):
        """
        Update task attributes.

        Args:
            **kwargs: Attributes to update
        """
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        self.updated_at = datetime.now()

    def is_blocked(self, completed_tasks: List[str]) -> bool:
        """
        Check if task is blocked by dependencies.

        Args:
            completed_tasks: List of completed task IDs

        Returns:
            True if task has unmet dependencies, False otherwise
        """
        if not self.dependencies:
            return False
        return not all(dep in completed_tasks for dep in self.dependencies)

    def add_tag(self, tag: str):
        """Add a tag to the task."""
        if tag not in self.tags:
            self.tags.append(tag)
            self.updated_at = datetime.now()

    def remove_tag(self, tag: str):
        """Remove a tag from the task."""
        if tag in self.tags:
            self.tags.remove(tag)
            self.updated_at = datetime.now()

    def add_dependency(self, task_id: str):
        """Add a task dependency."""
        if task_id not in self.dependencies:
            self.dependencies.append(task_id)
            self.updated_at = datetime.now()

    def remove_dependency(self, task_id: str):
        """Remove a task dependency."""
        if task_id in self.dependencies:
            self.dependencies.remove(task_id)
            self.updated_at = datetime.now()

    def add_subtask(self, task_id: str):
        """Add a subtask."""
        if task_id not in self.subtasks:
            self.subtasks.append(task_id)
            self.updated_at = datetime.now()

    def remove_subtask(self, task_id: str):
        """Remove a subtask."""
        if task_id in self.subtasks:
            self.subtasks.remove(task_id)
            self.updated_at = datetime.now()


def generate_task_id(prefix: str = "TASK") -> str:
    """
    Generate a unique task ID.

    Args:
        prefix: Task ID prefix (default: "TASK")

    Returns:
        Unique task ID string
    """
    import uuid
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    short_uuid = str(uuid.uuid4())[:8]
    return f"{prefix}-{timestamp}-{short_uuid}"
