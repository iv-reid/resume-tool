"""
Instruction Manager - Manages agent instruction templates and generation.
Serves instructions through MCP for task execution.
"""

from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime
import json
import re

from cli.task_model import Task
from cli.logger import CVProcessorLogger


class InstructionTemplate:
    """Represents an instruction template."""

    def __init__(self, name: str, template_path: Path, version: str = "1.0.0"):
        self.name = name
        self.template_path = template_path
        self.version = version
        self.content = self._load_template()

    def _load_template(self) -> str:
        """Load template content from file."""
        if self.template_path.exists():
            return self.template_path.read_text(encoding='utf-8')
        return ""

    def generate(self, context: Dict[str, Any]) -> str:
        """
        Generate instructions from template with context substitution.

        Args:
            context: Variables to substitute in template

        Returns:
            Generated instruction text
        """
        content = self.content

        # Simple variable substitution: {{variable_name}}
        for key, value in context.items():
            pattern = r'\{\{' + key + r'\}\}'
            content = re.sub(pattern, str(value), content)

        # Conditional sections: {{#if condition}}...{{/if}}
        content = self._process_conditionals(content, context)

        return content

    def _process_conditionals(self, content: str, context: Dict[str, Any]) -> str:
        """Process conditional sections in template."""
        # Match {{#if condition}}...{{/if}}
        pattern = r'\{\{#if\s+(\w+)\}\}(.*?)\{\{/if\}\}'

        def replace_conditional(match):
            condition = match.group(1)
            section_content = match.group(2)

            # Check if condition is true in context
            if context.get(condition):
                return section_content
            return ""

        return re.sub(pattern, replace_conditional, content, flags=re.DOTALL)


class InstructionManager:
    """
    Manages instruction templates and generates task-specific instructions.
    """

    def __init__(self, workspace_dir: str = "workspace/backlog/instructions"):
        """
        Initialize instruction manager.

        Args:
            workspace_dir: Base directory for instruction storage
        """
        self.workspace_dir = Path(workspace_dir)
        self.templates_dir = self.workspace_dir / "templates"
        self.generated_dir = self.workspace_dir / "generated"
        self.logger = CVProcessorLogger()

        # Initialize directories
        self._initialize_directories()

        # Load templates
        self.templates: Dict[str, InstructionTemplate] = {}
        self._load_templates()

    def _initialize_directories(self):
        """Create necessary directories if they don't exist."""
        self.workspace_dir.mkdir(parents=True, exist_ok=True)
        self.templates_dir.mkdir(parents=True, exist_ok=True)
        self.generated_dir.mkdir(parents=True, exist_ok=True)

    def _load_templates(self):
        """Load all instruction templates from templates directory."""
        for template_file in self.templates_dir.glob("*.md"):
            template_name = template_file.stem
            self.templates[template_name] = InstructionTemplate(
                name=template_name,
                template_path=template_file
            )
            self.logger.logger.debug(f"Loaded instruction template: {template_name}")

    def has_template(self, template_name: str) -> bool:
        """Check if a template exists."""
        return template_name in self.templates

    def get_template(self, template_name: str) -> Optional[InstructionTemplate]:
        """Get a template by name."""
        return self.templates.get(template_name)

    def list_templates(self) -> List[Dict[str, Any]]:
        """
        List all available instruction templates.

        Returns:
            List of template metadata
        """
        templates_list = []
        for name, template in self.templates.items():
            templates_list.append({
                'name': name,
                'version': template.version,
                'path': str(template.template_path)
            })
        return templates_list

    def generate_instructions(
        self,
        task: Task,
        template_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate task-specific instructions from template.

        Args:
            task: Task to generate instructions for
            template_name: Template to use (auto-detected if not provided)

        Returns:
            Generated instructions with metadata
        """
        try:
            # Auto-detect template if not provided
            if not template_name:
                template_name = self._detect_template(task)

            if not template_name or not self.has_template(template_name):
                self.logger.logger.warning(f"No template found for task {task.task_id}")
                return {
                    'success': False,
                    'error': 'No suitable template found'
                }

            template = self.get_template(template_name)

            # Build context from task
            context = self._build_context(task)

            # Generate instructions
            instructions_content = template.generate(context)

            # Save generated instructions
            output_file = self.generated_dir / f"{task.task_id}-instructions.md"
            output_file.write_text(instructions_content)

            result = {
                'success': True,
                'task_id': task.task_id,
                'template_name': template_name,
                'template_version': template.version,
                'instructions_markdown': instructions_content,
                'file_path': str(output_file),
                'generated_at': datetime.now().isoformat()
            }

            self.logger.logger.info(
                f"Generated instructions for task {task.task_id} using template {template_name}"
            )

            return result

        except Exception as e:
            self.logger.log_error(e, f"Generating instructions for task {task.task_id}")
            return {
                'success': False,
                'error': str(e)
            }

    def _detect_template(self, task: Task) -> Optional[str]:
        """
        Auto-detect appropriate template based on task attributes.

        Args:
            task: Task to detect template for

        Returns:
            Template name or None
        """
        # Check job-profile metadata first
        if task.metadata.get('job_profile'):
            return 'resume_generation'

        # Check task metadata for type
        task_type = task.metadata.get('type')

        if task_type == 'resume_generation':
            return 'resume_generation'

        # Check tags
        if 'resume-generation' in task.tags or 'resume' in task.tags:
            return 'resume_generation'

        if 'job-analysis' in task.tags or 'matching' in task.tags:
            return 'job_analysis'

        if 'optimization' in task.tags or 'quality' in task.tags:
            return 'cv_optimization'

        # Default template
        return 'default' if self.has_template('default') else None

    def _build_context(self, task: Task) -> Dict[str, Any]:
        """
        Build context dictionary from task for template substitution.

        Args:
            task: Task to build context from

        Returns:
            Context dictionary
        """
        context = {
            # Task info
            'task_id': task.task_id,
            'task_title': task.title,
            'task_description': task.description,
            'priority': task.priority.value,
            'status': task.status.value,
            'assignee': task.assignee or 'Unassigned',

            # Metadata
            'profile_id': task.metadata.get('profile_id', 'unknown'),
            'job_description': task.metadata.get('job_description', ''),
            'job_description_path': task.metadata.get('job_description_path', ''),
            'profile_path': task.metadata.get('profile_path', ''),

            # Paths
            'template_path': 'config/templates/template-cv.md',
            'validation_path': 'config/validation/checklist.md',
            'output_filename': f"{task.metadata.get('profile_id', 'unknown')}_resume.md",
            'report_filename': f"{task.metadata.get('profile_id', 'unknown')}_report.md",

            # Time
            'estimated_hours': task.estimated_hours,
            'due_date': task.due_date.isoformat() if task.due_date else 'Not set',
            'timestamp': datetime.now().isoformat(),

            # Conditional flags
            'high_priority': task.priority.value in ['high', 'critical'],
            'has_dependencies': len(task.dependencies) > 0,
            'dependencies': ', '.join(task.dependencies),

            # Quality thresholds
            'min_match_score': 70 if task.priority.value in ['high', 'critical'] else 60,

            # Template info (will be set by template)
            'template_name': '',
            'template_version': '',
            'task_type': task.metadata.get('type', 'general')
        }

        job_profile = task.metadata.get('job_profile', {})
        job_description_meta = job_profile.get('job_description', {})

        profile_id = job_profile.get('profile_id') or task.metadata.get('profile_id')
        if profile_id:
            context['profile_id'] = profile_id

        if job_profile.get('company'):
            context['company'] = job_profile.get('company')

        if job_profile.get('role'):
            context['role'] = job_profile.get('role')

        if job_profile.get('status'):
            context['job_profile_status'] = job_profile.get('status')

        job_description_text = job_description_meta.get('text')
        job_description_summary = job_description_meta.get('summary')
        if job_description_text:
            context['job_description'] = job_description_text
        elif job_description_summary:
            context['job_description'] = job_description_summary

        if job_description_meta.get('stored_path'):
            context['job_description_path'] = job_description_meta.get('stored_path')

        if job_description_meta.get('text_path'):
            context['job_description_text_path'] = job_description_meta.get('text_path')

        if job_description_meta.get('title'):
            context['job_description_title'] = job_description_meta.get('title')

        if job_description_meta.get('source_path'):
            context['job_description_source'] = job_description_meta.get('source_path')

        if job_profile:
            context['task_type'] = job_profile.get('task_type', context.get('task_type', 'resume_generation'))

        # Add any additional metadata
        for key, value in task.metadata.items():
            if key not in context:
                context[key] = value

        return context

    def create_template(
        self,
        template_name: str,
        content: str,
        version: str = "1.0.0"
    ) -> bool:
        """
        Create a new instruction template.

        Args:
            template_name: Name of the template
            content: Template content
            version: Template version

        Returns:
            True if created successfully
        """
        try:
            template_path = self.templates_dir / f"{template_name}.md"

            if template_path.exists():
                self.logger.logger.warning(f"Template {template_name} already exists")
                return False

            template_path.write_text(content)

            # Reload templates
            self.templates[template_name] = InstructionTemplate(
                name=template_name,
                template_path=template_path,
                version=version
            )

            self.logger.logger.info(f"Created instruction template: {template_name}")
            return True

        except Exception as e:
            self.logger.log_error(e, f"Creating template {template_name}")
            return False

    def update_template(
        self,
        template_name: str,
        content: str,
        version: Optional[str] = None
    ) -> bool:
        """
        Update an existing instruction template.

        Args:
            template_name: Name of the template
            content: New template content
            version: New version (auto-incremented if not provided)

        Returns:
            True if updated successfully
        """
        try:
            if not self.has_template(template_name):
                self.logger.logger.error(f"Template {template_name} not found")
                return False

            template_path = self.templates_dir / f"{template_name}.md"
            template_path.write_text(content)

            # Update version
            current_template = self.templates[template_name]
            new_version = version or self._increment_version(current_template.version)

            # Reload template
            self.templates[template_name] = InstructionTemplate(
                name=template_name,
                template_path=template_path,
                version=new_version
            )

            self.logger.logger.info(
                f"Updated instruction template: {template_name} to version {new_version}"
            )
            return True

        except Exception as e:
            self.logger.log_error(e, f"Updating template {template_name}")
            return False

    def _increment_version(self, version: str) -> str:
        """Increment patch version number."""
        parts = version.split('.')
        if len(parts) == 3:
            major, minor, patch = parts
            return f"{major}.{minor}.{int(patch) + 1}"
        return version

    def get_task_instructions(self, task_id: str, task: Task) -> Dict[str, Any]:
        """
        Get or generate instructions for a task.

        Args:
            task_id: Task ID
            task: Task object

        Returns:
            Instructions data
        """
        # Check if instructions already generated
        generated_file = self.generated_dir / f"{task_id}-instructions.md"

        if generated_file.exists():
            # Return existing instructions
            return {
                'success': True,
                'task_id': task_id,
                'instructions_markdown': generated_file.read_text(),
                'file_path': str(generated_file),
                'cached': True
            }

        # Generate new instructions
        return self.generate_instructions(task)
