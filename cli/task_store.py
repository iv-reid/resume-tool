"""
Git-Based Task Storage System
Handles reading, writing, and version control of tasks in markdown files.
"""

from pathlib import Path
from typing import List, Optional, Dict, Any
import json
import subprocess
from datetime import datetime

from cli.task_model import Task, TaskStatus, TaskPriority
from cli.logger import CVProcessorLogger


class TaskStore:
    """
    Git-based storage system for tasks.

    Tasks are stored as individual markdown files in workspace/backlog/tasks/
    with automatic git version control for task history.
    """

    def __init__(self, workspace_dir: str = "workspace/backlog"):
        """
        Initialize task store.

        Args:
            workspace_dir: Base directory for task storage
        """
        self.workspace_dir = Path(workspace_dir)
        self.tasks_dir = self.workspace_dir / "tasks"
        self.backlog_file = self.workspace_dir / "backlog.md"
        self.templates_dir = self.workspace_dir / "templates"
        self.logger = CVProcessorLogger()

        # Ensure directories exist
        self._initialize_directories()

    def _initialize_directories(self):
        """Create necessary directories if they don't exist."""
        self.workspace_dir.mkdir(parents=True, exist_ok=True)
        self.tasks_dir.mkdir(parents=True, exist_ok=True)
        self.templates_dir.mkdir(parents=True, exist_ok=True)

        # Create backlog index if it doesn't exist
        if not self.backlog_file.exists():
            self._create_backlog_index()

    def _create_backlog_index(self):
        """Create initial backlog index file."""
        content = """# Backlog Index

## Task Summary

This file contains a summary of all tasks in the backlog.

### Statistics
- Total Tasks: 0
- TODO: 0
- In Progress: 0
- Done: 0
- Blocked: 0

### Task List

| ID | Title | Status | Priority | Assignee | Due Date |
|----|-------|--------|----------|----------|----------|

---
*Last updated: {timestamp}*
""".format(timestamp=datetime.now().isoformat())

        self.backlog_file.write_text(content)

    def _get_task_file_path(self, task_id: str) -> Path:
        """
        Get file path for a task.

        Args:
            task_id: Task ID

        Returns:
            Path to task markdown file
        """
        return self.tasks_dir / f"{task_id}.md"

    def save_task(self, task: Task, commit_message: Optional[str] = None) -> bool:
        """
        Save task to markdown file.

        Args:
            task: Task to save
            commit_message: Optional git commit message

        Returns:
            True if save successful, False otherwise
        """
        try:
            # Update timestamp
            task.updated_at = datetime.now()

            # Write task to file
            file_path = self._get_task_file_path(task.task_id)
            file_path.write_text(task.to_markdown())

            # Update backlog index
            self._update_backlog_index()

            # Commit to git if in a git repository
            if commit_message:
                self._git_commit(file_path, commit_message or f"Update task {task.task_id}")

            self.logger.logger.info(f"Saved task {task.task_id} to {file_path}")
            return True

        except Exception as e:
            self.logger.log_error(e, f"Saving task {task.task_id}")
            return False

    def load_task(self, task_id: str) -> Optional[Task]:
        """
        Load task from markdown file.

        Args:
            task_id: Task ID to load

        Returns:
            Task instance or None if not found
        """
        try:
            file_path = self._get_task_file_path(task_id)

            if not file_path.exists():
                self.logger.logger.warning(f"Task file not found: {task_id}")
                return None

            content = file_path.read_text()
            task = Task.from_markdown(content)

            return task

        except Exception as e:
            self.logger.log_error(e, f"Loading task {task_id}")
            return None

    def delete_task(self, task_id: str, commit_message: Optional[str] = None) -> bool:
        """
        Delete task file.

        Args:
            task_id: Task ID to delete
            commit_message: Optional git commit message

        Returns:
            True if delete successful, False otherwise
        """
        try:
            file_path = self._get_task_file_path(task_id)

            if not file_path.exists():
                self.logger.logger.warning(f"Task file not found: {task_id}")
                return False

            # Remove file
            file_path.unlink()

            # Update backlog index
            self._update_backlog_index()

            # Commit to git if in a git repository
            if commit_message:
                self._git_commit(file_path, commit_message or f"Delete task {task_id}", add=False)

            self.logger.logger.info(f"Deleted task {task_id}")
            return True

        except Exception as e:
            self.logger.log_error(e, f"Deleting task {task_id}")
            return False

    def list_tasks(
        self,
        status: Optional[TaskStatus] = None,
        priority: Optional[TaskPriority] = None,
        assignee: Optional[str] = None,
        tags: Optional[List[str]] = None
    ) -> List[Task]:
        """
        List tasks with optional filtering.

        Args:
            status: Filter by status
            priority: Filter by priority
            assignee: Filter by assignee
            tags: Filter by tags (tasks must have all specified tags)

        Returns:
            List of tasks matching filters
        """
        try:
            tasks = []

            # Load all task files
            for task_file in self.tasks_dir.glob("*.md"):
                try:
                    content = task_file.read_text()
                    task = Task.from_markdown(content)

                    # Apply filters
                    if status and task.status != status:
                        continue
                    if priority and task.priority != priority:
                        continue
                    if assignee and task.assignee != assignee:
                        continue
                    if tags and not all(tag in task.tags for tag in tags):
                        continue

                    tasks.append(task)

                except Exception as e:
                    self.logger.logger.warning(f"Error loading task file {task_file}: {e}")
                    continue

            # Sort by creation date (newest first)
            tasks.sort(key=lambda t: t.created_at, reverse=True)

            return tasks

        except Exception as e:
            self.logger.log_error(e, "Listing tasks")
            return []

    def search_tasks(self, query: str) -> List[Task]:
        """
        Search tasks by title or description.

        Args:
            query: Search query string

        Returns:
            List of tasks matching the query
        """
        try:
            query_lower = query.lower()
            tasks = []

            for task_file in self.tasks_dir.glob("*.md"):
                try:
                    content = task_file.read_text()
                    task = Task.from_markdown(content)

                    # Search in title and description
                    if query_lower in task.title.lower() or query_lower in task.description.lower():
                        tasks.append(task)

                except Exception as e:
                    self.logger.logger.warning(f"Error loading task file {task_file}: {e}")
                    continue

            # Sort by relevance (title matches first, then description matches)
            tasks.sort(key=lambda t: (
                query_lower not in t.title.lower(),
                t.created_at
            ), reverse=True)

            return tasks

        except Exception as e:
            self.logger.log_error(e, f"Searching tasks for '{query}'")
            return []

    def get_task_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about tasks.

        Returns:
            Dictionary with task statistics
        """
        try:
            all_tasks = self.list_tasks()

            stats = {
                'total': len(all_tasks),
                'by_status': {
                    TaskStatus.TODO.value: 0,
                    TaskStatus.IN_PROGRESS.value: 0,
                    TaskStatus.DONE.value: 0,
                    TaskStatus.BLOCKED.value: 0
                },
                'by_priority': {
                    TaskPriority.LOW.value: 0,
                    TaskPriority.MEDIUM.value: 0,
                    TaskPriority.HIGH.value: 0,
                    TaskPriority.CRITICAL.value: 0
                },
                'by_assignee': {},
                'total_estimated_hours': 0.0,
                'total_actual_hours': 0.0
            }

            for task in all_tasks:
                stats['by_status'][task.status.value] += 1
                stats['by_priority'][task.priority.value] += 1

                if task.assignee:
                    stats['by_assignee'][task.assignee] = stats['by_assignee'].get(task.assignee, 0) + 1

                stats['total_estimated_hours'] += task.estimated_hours
                stats['total_actual_hours'] += task.actual_hours

            return stats

        except Exception as e:
            self.logger.log_error(e, "Getting task statistics")
            return {}

    def _update_backlog_index(self):
        """Update the backlog index file with current task summary."""
        try:
            all_tasks = self.list_tasks()
            stats = self.get_task_statistics()

            # Build backlog index content
            content = f"""# Backlog Index

## Task Summary

This file contains a summary of all tasks in the backlog.

### Statistics
- Total Tasks: {stats['total']}
- TODO: {stats['by_status']['todo']}
- In Progress: {stats['by_status']['in-progress']}
- Done: {stats['by_status']['done']}
- Blocked: {stats['by_status']['blocked']}

### Task List

| ID | Title | Status | Priority | Assignee | Due Date |
|----|-------|--------|----------|----------|----------|
"""

            for task in all_tasks:
                due_date = task.due_date.date().isoformat() if task.due_date else "-"
                assignee = task.assignee or "Unassigned"
                content += f"| {task.task_id} | {task.title} | {task.status.value} | {task.priority.value} | {assignee} | {due_date} |\n"

            content += f"\n---\n*Last updated: {datetime.now().isoformat()}*\n"

            self.backlog_file.write_text(content)

        except Exception as e:
            self.logger.log_error(e, "Updating backlog index")

    def _git_commit(self, file_path: Path, message: str, add: bool = True):
        """
        Commit changes to git repository.

        Args:
            file_path: File to commit
            message: Commit message
            add: Whether to add the file (True) or remove it (False)
        """
        try:
            # Check if we're in a git repository
            result = subprocess.run(
                ['git', 'rev-parse', '--git-dir'],
                cwd=self.workspace_dir,
                capture_output=True,
                text=True
            )

            if result.returncode != 0:
                # Not a git repository, skip git operations
                return

            # Add or remove the file
            if add:
                subprocess.run(['git', 'add', str(file_path)], cwd=self.workspace_dir, check=True)
            else:
                subprocess.run(['git', 'rm', str(file_path)], cwd=self.workspace_dir, check=True)

            # Commit changes
            subprocess.run(
                ['git', 'commit', '-m', message],
                cwd=self.workspace_dir,
                check=True
            )

        except subprocess.CalledProcessError as e:
            # Git operation failed, log but don't raise
            self.logger.logger.debug(f"Git operation failed: {e}")
        except FileNotFoundError:
            # Git not available, skip git operations
            self.logger.logger.debug("Git not available, skipping version control")

    def export_to_json(self, output_file: Path):
        """
        Export all tasks to JSON file.

        Args:
            output_file: Path to output JSON file
        """
        try:
            all_tasks = self.list_tasks()
            tasks_data = [task.to_dict() for task in all_tasks]

            with open(output_file, 'w') as f:
                json.dump({
                    'exported_at': datetime.now().isoformat(),
                    'total_tasks': len(tasks_data),
                    'tasks': tasks_data
                }, f, indent=2)

            self.logger.logger.info(f"Exported {len(tasks_data)} tasks to {output_file}")

        except Exception as e:
            self.logger.log_error(e, "Exporting tasks to JSON")

    def import_from_json(self, input_file: Path):
        """
        Import tasks from JSON file.

        Args:
            input_file: Path to input JSON file
        """
        try:
            with open(input_file, 'r') as f:
                data = json.load(f)

            tasks_data = data.get('tasks', [])
            imported_count = 0

            for task_data in tasks_data:
                try:
                    task = Task.from_dict(task_data)
                    self.save_task(task, commit_message=f"Import task {task.task_id}")
                    imported_count += 1
                except Exception as e:
                    self.logger.logger.warning(f"Error importing task: {e}")
                    continue

            self.logger.logger.info(f"Imported {imported_count} tasks from {input_file}")

        except Exception as e:
            self.logger.log_error(e, "Importing tasks from JSON")
