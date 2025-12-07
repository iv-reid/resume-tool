"""
Backlog Manager - Core Task Management Functionality
Provides high-level interface for task CRUD operations, dependency management, and workflows.
"""

from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime
import shutil
import textwrap

from cli.task_model import Task, TaskStatus, TaskPriority, generate_task_id
from cli.task_store import TaskStore
from cli.logger import CVProcessorLogger
from cli.workspace_utils import get_workspace_dir
from cli.token_estimator import TokenEstimator


class BacklogManager:
    """
    Backlog Manager for task management operations.

    Provides high-level interface for:
    - Creating, reading, updating, and deleting tasks
    - Managing task dependencies and subtasks
    - Task status transitions and workflows
    - Searching and filtering tasks
    - Task statistics and reporting
    """

    def __init__(self, workspace_dir: Optional[str] = None):
        """
        Initialize backlog manager.

        Args:
            workspace_dir: Base directory for task storage. If None, uses safe default.
        """
        if workspace_dir:
            self.store = TaskStore(workspace_dir)
        else:
            # Use safe workspace directory
            safe_workspace = get_workspace_dir('backlog')
            self.store = TaskStore(str(safe_workspace))

        self.logger = CVProcessorLogger()
        self.job_description_dir = self.store.workspace_dir / "job_descriptions"
        self.job_description_dir.mkdir(parents=True, exist_ok=True)

    def _merge_dicts(self, base: Dict[str, Any], updates: Dict[str, Any]) -> Dict[str, Any]:
        """Recursively merge two dictionaries without modifying inputs."""
        result = dict(base or {})
        for key, value in (updates or {}).items():
            if (
                isinstance(result.get(key), dict)
                and isinstance(value, dict)
            ):
                result[key] = self._merge_dicts(result[key], value)
            else:
                result[key] = value
        return result

    def _extract_pdf_text(self, pdf_path: Path) -> str:
        """Extract text from a PDF using PyPDF2 if available."""
        try:
            from PyPDF2 import PdfReader

            text_content: List[str] = []
            with pdf_path.open("rb") as buffer:
                reader = PdfReader(buffer)
                for page in reader.pages:
                    page_text = page.extract_text() or ""
                    if page_text:
                        text_content.append(page_text)

            return "\n".join(text_content)
        except Exception as exc:
            self.logger.logger.warning(
                f"Failed to extract text from job description {pdf_path}: {exc}"
            )
            return ""

    def _summarize_job_description(self, text: str, max_chars: int = 400) -> str:
        """Build a short summary snippet from raw job description text."""
        if not text:
            return ""

        lines = [line.strip() for line in text.splitlines() if line.strip()]
        if not lines:
            return ""

        snippet = " ".join(lines[:8])
        return textwrap.shorten(snippet, width=max_chars, placeholder="…")

    def _infer_job_title(self, file_path: Path, text: str) -> str:
        """Infer a human-readable job title from the text or file name."""
        lines = [line.strip() for line in text.splitlines() if line.strip()] if text else []
        for line in lines[:5]:
            if len(line) > 3 and not line.isupper():
                return line
        if lines:
            return lines[0]
        return file_path.stem.replace("_", " ").title()

    def _ingest_job_description(self, job_description_path: Path) -> Dict[str, Any]:
        """Copy the job description into the workspace and gather metadata."""
        if not job_description_path.exists():
            raise FileNotFoundError(f"Job description not found: {job_description_path}")

        destination = self.job_description_dir / job_description_path.name
        try:
            if job_description_path.resolve() != destination.resolve():
                shutil.copy2(job_description_path, destination)
        except Exception as exc:
            self.logger.logger.warning(
                f"Unable to copy job description {job_description_path} -> {destination}: {exc}"
            )
            destination = job_description_path

        text_content = ""
        suffix = job_description_path.suffix.lower()
        if suffix == ".pdf":
            text_content = self._extract_pdf_text(destination)
        elif suffix in {".txt", ".md"}:
            try:
                text_content = destination.read_text()
            except Exception as exc:
                self.logger.logger.warning(
                    f"Failed to read text from job description {destination}: {exc}"
                )

        summary = self._summarize_job_description(text_content)
        inferred_title = self._infer_job_title(job_description_path, text_content)

        text_path: Optional[Path] = None
        if suffix == ".pdf" and text_content:
            text_path = destination.with_suffix(".txt")
            try:
                text_path.write_text(text_content)
            except Exception as exc:
                self.logger.logger.warning(
                    f"Failed to persist extracted text for {destination}: {exc}"
                )
                text_path = None
        elif suffix in {".txt", ".md"}:
            text_path = destination

        metadata: Dict[str, Any] = {
            "source_path": str(job_description_path.resolve()),
            "stored_path": str(destination),
            "text_path": str(text_path) if text_path else None,
            "summary": summary,
            "title": inferred_title,
            "text": text_content,
        }

        return metadata

    def _update_job_profile_status(self, task: Task, status: str):
        """Update job profile status metadata when present."""
        if "job_profile" not in task.metadata:
            return

        job_profile_meta = dict(task.metadata.get("job_profile", {}))
        job_profile_meta["status"] = status
        job_profile_meta["status_updated_at"] = datetime.now().isoformat()
        task.metadata["job_profile"] = job_profile_meta

    def _build_job_profile_description(
        self,
        role: str,
        company: Optional[str],
        summary: str
    ) -> str:
        """Create a default task description for job profile work."""
        header = f"Create tailored profile for {role}"
        if company:
            header += f" at {company}"
        body_parts = [header + "."]
        if summary:
            body_parts.extend([
                "",
                "Job Summary:",
                summary,
            ])
        return "\n".join(body_parts)

    # ===== CRUD Operations =====

    def create_task(
        self,
        title: str,
        description: str = "",
        priority: TaskPriority = TaskPriority.MEDIUM,
        assignee: Optional[str] = None,
        tags: Optional[List[str]] = None,
        due_date: Optional[datetime] = None,
        estimated_hours: float = 0.0,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Task:
        """
        Create a new task.

        Args:
            title: Task title
            description: Task description
            priority: Task priority
            assignee: Person/agent assigned to the task
            tags: List of tags
            due_date: Due date
            estimated_hours: Estimated time to complete
            metadata: Custom metadata

        Returns:
            Created task instance
        """
        try:
            # Generate unique task ID
            task_id = generate_task_id()

            # Create task
            task = Task(
                task_id=task_id,
                title=title,
                description=description,
                priority=priority,
                assignee=assignee,
                tags=tags or [],
                due_date=due_date,
                estimated_hours=estimated_hours,
                metadata=metadata or {}
            )

            # Save task
            self.store.save_task(task, commit_message=f"Create task: {title}")

            self.logger.logger.info(f"Created task {task_id}: {title}")
            return task

        except Exception as e:
            self.logger.log_error(e, f"Creating task '{title}'")
            raise

    def create_job_profile_task(
        self,
        job_description_path: str,
        title: Optional[str] = None,
        description: str = "",
        priority: TaskPriority = TaskPriority.MEDIUM,
        assignee: Optional[str] = None,
        tags: Optional[List[str]] = None,
        due_date: Optional[datetime] = None,
        estimated_hours: float = 0.0,
        profile_id: Optional[str] = None,
        company: Optional[str] = None,
        role: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Task:
        """Create a backlog task tailored to a specific job description."""
        job_path = Path(job_description_path).expanduser()
        job_metadata = self._ingest_job_description(job_path)

        resolved_role = role or job_metadata.get("title") or job_path.stem
        task_title = title or f"Create profile for {resolved_role}"
        task_description = description or self._build_job_profile_description(
            resolved_role,
            company,
            job_metadata.get("summary", "")
        )

        base_metadata = metadata or {}
        job_profile_metadata = {
            "job_description": job_metadata,
            "company": company,
            "role": resolved_role,
            "profile_id": profile_id,
            "created_at": datetime.now().isoformat(),
            "status": "pending",
            "metrics": {
                "match_score": None,
                "skills_alignment": [],
                "skills_gaps": [],
                "highlights": [],
                "notes": "",
            },
        }

        overlay_metadata = {
            "profile_id": profile_id,
            "company": company,
            "role": resolved_role,
            "type": base_metadata.get("type", "resume_generation"),
            "job_description": job_metadata.get("text") or job_metadata.get("summary") or "",
            "job_description_summary": job_metadata.get("summary"),
            "job_description_title": job_metadata.get("title"),
            "job_description_path": job_metadata.get("stored_path"),
            "job_description_text_path": job_metadata.get("text_path"),
            "job_description_source": job_metadata.get("source_path"),
        }
        overlay_metadata = {
            key: value
            for key, value in overlay_metadata.items()
            if value is not None
        }

        combined_metadata = self._merge_dicts(overlay_metadata, base_metadata)
        combined_metadata = self._merge_dicts(
            combined_metadata,
            {"job_profile": job_profile_metadata}
        )
        if not combined_metadata.get("type"):
            combined_metadata["type"] = "resume_generation"

        combined_tags = set(tags or [])
        combined_tags.update({"job-profile", "job-description"})
        if company:
            combined_tags.add(company.lower().replace(" ", "-"))

        task = self.create_task(
            title=task_title,
            description=task_description,
            priority=priority,
            assignee=assignee,
            tags=sorted(combined_tags),
            due_date=due_date,
            estimated_hours=estimated_hours,
            metadata=combined_metadata
        )

        return task

    def get_task(self, task_id: str) -> Optional[Task]:
        """
        Get a task by ID.

        Args:
            task_id: Task ID

        Returns:
            Task instance or None if not found
        """
        return self.store.load_task(task_id)

    def update_task(
        self,
        task_id: str,
        **updates
    ) -> bool:
        """
        Update task attributes.

        Args:
            task_id: Task ID
            **updates: Attributes to update

        Returns:
            True if update successful, False otherwise
        """
        try:
            # Load task
            task = self.store.load_task(task_id)
            if not task:
                self.logger.logger.error(f"Task not found: {task_id}")
                return False

            # Update attributes
            task.update(**updates)

            # Save task
            self.store.save_task(task, commit_message=f"Update task {task_id}")

            self.logger.logger.info(f"Updated task {task_id}")
            return True

        except Exception as e:
            self.logger.log_error(e, f"Updating task {task_id}")
            return False

    def delete_task(self, task_id: str) -> bool:
        """
        Delete a task.

        Args:
            task_id: Task ID

        Returns:
            True if delete successful, False otherwise
        """
        try:
            # Check if task exists
            task = self.store.load_task(task_id)
            if not task:
                self.logger.logger.error(f"Task not found: {task_id}")
                return False

            # Delete task
            self.store.delete_task(task_id, commit_message=f"Delete task {task_id}")

            self.logger.logger.info(f"Deleted task {task_id}")
            return True

        except Exception as e:
            self.logger.log_error(e, f"Deleting task {task_id}")
            return False

    # ===== Task Listing and Filtering =====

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
            tags: Filter by tags

        Returns:
            List of tasks matching filters
        """
        return self.store.list_tasks(status, priority, assignee, tags)

    def search_tasks(self, query: str) -> List[Task]:
        """
        Search tasks by title or description.

        Args:
            query: Search query

        Returns:
            List of matching tasks
        """
        return self.store.search_tasks(query)

    # ===== Status Management =====

    def update_status(self, task_id: str, status: TaskStatus, notes: str = "") -> bool:
        """
        Update task status.

        Args:
            task_id: Task ID
            status: New status
            notes: Optional status change notes

        Returns:
            True if update successful, False otherwise
        """
        try:
            task = self.store.load_task(task_id)
            if not task:
                self.logger.logger.error(f"Task not found: {task_id}")
                return False

            # Update status
            old_status = task.status
            task.status = status
            task.updated_at = datetime.now()

            if 'job_profile' in task.metadata:
                status_mapping = {
                    TaskStatus.TODO: 'pending',
                    TaskStatus.IN_PROGRESS: 'in-progress',
                    TaskStatus.DONE: 'completed',
                    TaskStatus.BLOCKED: 'blocked',
                }
                self._update_job_profile_status(
                    task,
                    status_mapping.get(status, status.value)
                )

            # Add notes to metadata if provided
            if notes:
                if 'status_history' not in task.metadata:
                    task.metadata['status_history'] = []
                task.metadata['status_history'].append({
                    'timestamp': datetime.now().isoformat(),
                    'from': old_status.value,
                    'to': status.value,
                    'notes': notes
                })

            # Save task
            self.store.save_task(task, commit_message=f"Update status: {task_id} -> {status.value}")

            self.logger.logger.info(f"Updated status for {task_id}: {old_status.value} -> {status.value}")
            return True

        except Exception as e:
            self.logger.log_error(e, f"Updating status for task {task_id}")
            return False

    def start_task(self, task_id: str, assignee: Optional[str] = None) -> bool:
        """
        Start working on a task (move to IN_PROGRESS).

        Args:
            task_id: Task ID
            assignee: Optional assignee to set

        Returns:
            True if successful, False otherwise
        """
        try:
            task = self.store.load_task(task_id)
            if not task:
                self.logger.logger.error(f"Task not found: {task_id}")
                return False

            # Check for blocking dependencies
            completed_tasks = [t.task_id for t in self.list_tasks(status=TaskStatus.DONE)]
            if task.is_blocked(completed_tasks):
                blocking_deps = [dep for dep in task.dependencies if dep not in completed_tasks]
                self.logger.logger.error(
                    f"Cannot start task {task_id}: blocked by dependencies {blocking_deps}"
                )
                return False

            # Update status and assignee
            updates = {'status': TaskStatus.IN_PROGRESS}
            if assignee:
                updates['assignee'] = assignee

            if 'job_profile' in task.metadata:
                job_profile_meta = dict(task.metadata.get('job_profile', {}))
                job_profile_meta['status'] = 'in-progress'
                job_profile_meta['status_updated_at'] = datetime.now().isoformat()
                updates['metadata'] = self._merge_dicts(
                    task.metadata,
                    {'job_profile': job_profile_meta}
                )

            # Estimate token cost before starting task
            if task.estimated_token_cost == 0:
                try:
                    llm_provider = assignee or 'default'
                    # Normalize provider name
                    normalized_provider = TokenEstimator.normalize_provider(llm_provider)
                    
                    # Estimate based on task content
                    estimated_tokens = TokenEstimator.estimate_task_cost(
                        task_description=task.description,
                        llm_provider=normalized_provider
                    )
                    updates['estimated_token_cost'] = estimated_tokens
                    self.logger.logger.info(
                        f"Estimated {estimated_tokens} tokens for task {task_id} using {normalized_provider}"
                    )
                except Exception as e:
                    self.logger.logger.warning(f"Failed to estimate token cost: {e}")

            return self.update_task(task_id, **updates)

        except Exception as e:
            self.logger.log_error(e, f"Starting task {task_id}")
            return False

    def complete_task(
        self,
        task_id: str,
        completion_details: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Mark task as completed and capture optional scoring metadata."""
        try:
            task = self.store.load_task(task_id)
            if not task:
                self.logger.logger.error(f"Task not found: {task_id}")
                return False

            details = completion_details or {}
            notes = details.get('notes') or "Task completed"

            if 'actual_hours' in details and details['actual_hours'] is not None:
                task.actual_hours = float(details['actual_hours'])

            # Update token cost if provided
            if 'actual_token_cost' in details and details['actual_token_cost'] is not None:
                task.actual_token_cost = int(details['actual_token_cost'])
            elif 'input_tokens' in details and 'output_tokens' in details:
                # Calculate total from input/output tokens
                task.actual_token_cost = int(details['input_tokens']) + int(details['output_tokens'])

            if 'metadata' in details and isinstance(details['metadata'], dict):
                task.metadata = self._merge_dicts(task.metadata, details['metadata'])

            metrics = details.get('metrics')
            if isinstance(metrics, dict):
                job_profile_meta = dict(task.metadata.get('job_profile', {}))
                existing_metrics = job_profile_meta.get('metrics', {})
                job_profile_meta['metrics'] = self._merge_dicts(existing_metrics, metrics)
                job_profile_meta['metrics']['updated_at'] = datetime.now().isoformat()
                job_profile_meta['status'] = 'completed'
                job_profile_meta['completed_at'] = datetime.now().isoformat()
                task.metadata['job_profile'] = job_profile_meta

            old_status = task.status
            task.status = TaskStatus.DONE
            task.updated_at = datetime.now()

            if 'job_profile' in task.metadata:
                self._update_job_profile_status(task, 'completed')

            status_history = task.metadata.get('status_history', [])
            status_history.append({
                'timestamp': datetime.now().isoformat(),
                'from': old_status.value,
                'to': TaskStatus.DONE.value,
                'notes': notes
            })
            task.metadata['status_history'] = status_history

            self.store.save_task(task, commit_message=f"Complete task {task_id}")

            self.logger.logger.info(f"Completed task {task_id}")
            return True

        except Exception as e:
            self.logger.log_error(e, f"Completing task {task_id}")
            return False

    def block_task(self, task_id: str, reason: str = "") -> bool:
        """
        Mark task as blocked.

        Args:
            task_id: Task ID
            reason: Reason for blocking

        Returns:
            True if successful, False otherwise
        """
        return self.update_status(task_id, TaskStatus.BLOCKED, reason)

    # ===== Dependency Management =====

    def add_dependency(self, task_id: str, depends_on: str) -> bool:
        """
        Add a task dependency.

        Args:
            task_id: Task ID
            depends_on: Task ID that this task depends on

        Returns:
            True if successful, False otherwise
        """
        try:
            # Verify both tasks exist
            task = self.store.load_task(task_id)
            dependency_task = self.store.load_task(depends_on)

            if not task:
                self.logger.logger.error(f"Task not found: {task_id}")
                return False

            if not dependency_task:
                self.logger.logger.error(f"Dependency task not found: {depends_on}")
                return False

            # Check for circular dependencies
            if self._would_create_circular_dependency(task_id, depends_on):
                self.logger.logger.error(
                    f"Cannot add dependency: would create circular dependency"
                )
                return False

            # Add dependency
            task.add_dependency(depends_on)

            # Save task
            self.store.save_task(task, commit_message=f"Add dependency: {task_id} depends on {depends_on}")

            self.logger.logger.info(f"Added dependency: {task_id} depends on {depends_on}")
            return True

        except Exception as e:
            self.logger.log_error(e, f"Adding dependency for task {task_id}")
            return False

    def remove_dependency(self, task_id: str, depends_on: str) -> bool:
        """
        Remove a task dependency.

        Args:
            task_id: Task ID
            depends_on: Dependency task ID to remove

        Returns:
            True if successful, False otherwise
        """
        try:
            task = self.store.load_task(task_id)
            if not task:
                self.logger.logger.error(f"Task not found: {task_id}")
                return False

            # Remove dependency
            task.remove_dependency(depends_on)

            # Save task
            self.store.save_task(task, commit_message=f"Remove dependency: {task_id} no longer depends on {depends_on}")

            self.logger.logger.info(f"Removed dependency: {task_id} -> {depends_on}")
            return True

        except Exception as e:
            self.logger.log_error(e, f"Removing dependency for task {task_id}")
            return False

    def _would_create_circular_dependency(self, task_id: str, depends_on: str) -> bool:
        """
        Check if adding a dependency would create a circular dependency.

        Args:
            task_id: Task ID
            depends_on: Proposed dependency task ID

        Returns:
            True if circular dependency would be created, False otherwise
        """
        visited = set()

        def has_path(from_task: str, to_task: str) -> bool:
            """Check if there's a dependency path from from_task to to_task."""
            if from_task == to_task:
                return True

            if from_task in visited:
                return False

            visited.add(from_task)

            task = self.store.load_task(from_task)
            if not task:
                return False

            for dep in task.dependencies:
                if has_path(dep, to_task):
                    return True

            return False

        # Check if depends_on has a path back to task_id
        return has_path(depends_on, task_id)

    def get_blocked_tasks(self) -> List[Task]:
        """
        Get all tasks that are blocked by dependencies.

        Returns:
            List of blocked tasks
        """
        all_tasks = self.list_tasks()
        completed_tasks = [t.task_id for t in self.list_tasks(status=TaskStatus.DONE)]

        blocked = []
        for task in all_tasks:
            if task.status != TaskStatus.DONE and task.is_blocked(completed_tasks):
                blocked.append(task)

        return blocked

    def get_ready_tasks(self) -> List[Task]:
        """
        Get all tasks that are ready to be worked on (no blocking dependencies).

        Returns:
            List of ready tasks
        """
        all_tasks = self.list_tasks()
        completed_tasks = [t.task_id for t in self.list_tasks(status=TaskStatus.DONE)]

        ready = []
        for task in all_tasks:
            if task.status == TaskStatus.TODO and not task.is_blocked(completed_tasks):
                ready.append(task)

        return ready

    # ===== Subtask Management =====

    def add_subtask(self, parent_task_id: str, subtask_id: str) -> bool:
        """
        Add a subtask to a parent task.

        Args:
            parent_task_id: Parent task ID
            subtask_id: Subtask ID

        Returns:
            True if successful, False otherwise
        """
        try:
            parent_task = self.store.load_task(parent_task_id)
            subtask = self.store.load_task(subtask_id)

            if not parent_task:
                self.logger.logger.error(f"Parent task not found: {parent_task_id}")
                return False

            if not subtask:
                self.logger.logger.error(f"Subtask not found: {subtask_id}")
                return False

            # Add subtask
            parent_task.add_subtask(subtask_id)

            # Save parent task
            self.store.save_task(parent_task, commit_message=f"Add subtask {subtask_id} to {parent_task_id}")

            self.logger.logger.info(f"Added subtask {subtask_id} to {parent_task_id}")
            return True

        except Exception as e:
            self.logger.log_error(e, f"Adding subtask to {parent_task_id}")
            return False

    # ===== Tag Management =====

    def add_tag(self, task_id: str, tag: str) -> bool:
        """
        Add a tag to a task.

        Args:
            task_id: Task ID
            tag: Tag to add

        Returns:
            True if successful, False otherwise
        """
        try:
            task = self.store.load_task(task_id)
            if not task:
                self.logger.logger.error(f"Task not found: {task_id}")
                return False

            task.add_tag(tag)
            self.store.save_task(task, commit_message=f"Add tag '{tag}' to {task_id}")

            return True

        except Exception as e:
            self.logger.log_error(e, f"Adding tag to task {task_id}")
            return False

    def remove_tag(self, task_id: str, tag: str) -> bool:
        """
        Remove a tag from a task.

        Args:
            task_id: Task ID
            tag: Tag to remove

        Returns:
            True if successful, False otherwise
        """
        try:
            task = self.store.load_task(task_id)
            if not task:
                self.logger.logger.error(f"Task not found: {task_id}")
                return False

            task.remove_tag(tag)
            self.store.save_task(task, commit_message=f"Remove tag '{tag}' from {task_id}")

            return True

        except Exception as e:
            self.logger.log_error(e, f"Removing tag from task {task_id}")
            return False

    # ===== Statistics and Reporting =====

    def get_statistics(self) -> Dict[str, Any]:
        """
        Get task statistics.

        Returns:
            Dictionary with statistics
        """
        return self.store.get_task_statistics()

    def export_tasks(self, output_file: Path):
        """
        Export all tasks to JSON.

        Args:
            output_file: Output file path
        """
        self.store.export_to_json(output_file)

    def import_tasks(self, input_file: Path):
        """
        Import tasks from JSON.

        Args:
            input_file: Input file path
        """
        self.store.import_from_json(input_file)
