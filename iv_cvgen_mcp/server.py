"""
MCP Server Implementation
Provides MCP server for AI agent integration with the resume generation system.
"""

from typing import Dict, Any, List, Optional, Callable
import uuid
from pathlib import Path

from iv_cvgen_mcp.protocol import MCPTool, MCPToolParameter, MCPMessage, MCPErrorCode
from cli.backlog_manager import BacklogManager
from cli.task_model import TaskStatus, TaskPriority
from cli.logger import CVProcessorLogger
from cli.instruction_manager import InstructionManager
from cli.job_post_scraper import JobPostScraper
from cli.job_search import JobCollector, JobSearchStore


class ResumeGenerationMCPServer:
    """
    MCP Server for Resume Generation and Task Management.

    Provides tools for AI agents to:
    - Manage tasks and backlogs
    - Generate personalized resumes
    - Analyze job matches
    - Track progress
    """

    def __init__(self, workspace_dir: str = "workspace"):
        """
        Initialize MCP server.

        Args:
            workspace_dir: Base workspace directory
        """
        self.workspace_dir = Path(workspace_dir)
        self.backlog_manager = BacklogManager(str(self.workspace_dir / "backlog"))
        self.instruction_manager = InstructionManager(str(self.workspace_dir / "backlog" / "instructions"))
        self.job_scraper = JobPostScraper()
        self.job_collector = JobCollector()
        self.job_store = JobSearchStore()
        self.logger = CVProcessorLogger()
        self.tools: Dict[str, MCPTool] = {}

        # Register all tools
        self._register_tools()

    def _register_tools(self):
        """Register all available MCP tools."""
        # Task management tools
        self._register_task_tools()

        # Resume generation tools
        self._register_resume_tools()

        # Job post import tools
        self._register_job_import_tools()

        # Job search tools
        self._register_job_search_tools()

        # Instruction management tools
        self._register_instruction_tools()

        # Workspace and file management tools
        self._register_workspace_tools()

        # Validation and quality check tools
        self._register_validation_tools()

        # Agent capability and discovery tools
        self._register_agent_tools()

        # Error handling and retry tools
        self._register_error_tools()

    def _register_task_tools(self):
        """Register task management tools."""
        # Create Task
        self.register_tool(MCPTool(
            name="create_task",
            description="Create a new task in the backlog",
            parameters=[
                MCPToolParameter("title", "string", "Task title", required=True),
                MCPToolParameter("description", "string", "Task description", required=False, default=""),
                MCPToolParameter("priority", "string", "Task priority", required=False,
                               enum=["low", "medium", "high", "critical"], default="medium"),
                MCPToolParameter("assignee", "string", "Task assignee", required=False),
                MCPToolParameter("tags", "array", "Task tags", required=False),
                MCPToolParameter("estimated_hours", "number", "Estimated hours", required=False, default=0.0)
            ],
            handler=self._create_task_handler
        ))

        # Get Task
        self.register_tool(MCPTool(
            name="get_task",
            description="Get a task by ID",
            parameters=[
                MCPToolParameter("task_id", "string", "Task ID", required=True)
            ],
            handler=self._get_task_handler
        ))

        # Update Task
        self.register_tool(MCPTool(
            name="update_task",
            description="Update task properties",
            parameters=[
                MCPToolParameter("task_id", "string", "Task ID", required=True),
                MCPToolParameter("status", "string", "Task status", required=False,
                               enum=["todo", "in-progress", "done", "blocked"]),
                MCPToolParameter("priority", "string", "Task priority", required=False,
                               enum=["low", "medium", "high", "critical"]),
                MCPToolParameter("assignee", "string", "Task assignee", required=False),
                MCPToolParameter("progress_notes", "string", "Progress notes", required=False)
            ],
            handler=self._update_task_handler
        ))

        # List Tasks
        self.register_tool(MCPTool(
            name="list_tasks",
            description="List tasks with optional filtering",
            parameters=[
                MCPToolParameter("status", "string", "Filter by status", required=False,
                               enum=["todo", "in-progress", "done", "blocked"]),
                MCPToolParameter("assignee", "string", "Filter by assignee", required=False),
                MCPToolParameter("tags", "array", "Filter by tags", required=False)
            ],
            handler=self._list_tasks_handler
        ))

        # Add Dependency
        self.register_tool(MCPTool(
            name="add_dependency",
            description="Add a dependency between tasks",
            parameters=[
                MCPToolParameter("task_id", "string", "Task ID", required=True),
                MCPToolParameter("depends_on", "string", "Dependency task ID", required=True)
            ],
            handler=self._add_dependency_handler
        ))

        # Start Task
        self.register_tool(MCPTool(
            name="start_task",
            description="Start working on a task",
            parameters=[
                MCPToolParameter("task_id", "string", "Task ID", required=True),
                MCPToolParameter("assignee", "string", "Task assignee", required=False)
            ],
            handler=self._start_task_handler
        ))

        # Complete Task
        self.register_tool(MCPTool(
            name="complete_task",
            description="Mark task as completed",
            parameters=[
                MCPToolParameter("task_id", "string", "Task ID", required=True),
                MCPToolParameter("match_score", "number", "Final match score", required=False),
                MCPToolParameter("strengths", "array", "Aligned strengths", required=False),
                MCPToolParameter("gaps", "array", "Identified gaps", required=False),
                MCPToolParameter("notes", "string", "Completion notes", required=False),
                MCPToolParameter("actual_hours", "number", "Actual hours spent", required=False),
                MCPToolParameter("actual_token_cost", "number", "Actual token cost", required=False),
                MCPToolParameter("input_tokens", "number", "Input tokens used", required=False),
                MCPToolParameter("output_tokens", "number", "Output tokens generated", required=False)
            ],
            handler=self._complete_task_handler
        ))

        # Get Statistics
        self.register_tool(MCPTool(
            name="get_task_statistics",
            description="Get task statistics and metrics",
            parameters=[],
            handler=self._get_statistics_handler
        ))

    def _register_resume_tools(self):
        """Register resume-specific tools."""
        # Create Resume Task
        self.register_tool(MCPTool(
            name="create_resume_task",
            description="Create a new resume generation task",
            parameters=[
                MCPToolParameter("title", "string", "Task title", required=True),
                MCPToolParameter("job_description", "string", "Job description content or file path", required=True),
                MCPToolParameter("profile_id", "string", "Personal profile ID", required=True),
                MCPToolParameter("priority", "string", "Task priority", required=False,
                               enum=["low", "medium", "high", "critical"], default="medium")
            ],
            handler=self._create_resume_task_handler
        ))

        # Generate Resume
        self.register_tool(MCPTool(
            name="generate_resume",
            description="Generate a personalized resume",
            parameters=[
                MCPToolParameter("task_id", "string", "Associated task ID", required=False),
                MCPToolParameter("job_description", "string", "Job description content or file path", required=True),
                MCPToolParameter("profile_id", "string", "Personal profile ID", required=True)
            ],
            handler=self._generate_resume_handler
        ))

        # Analyze Job Match
        self.register_tool(MCPTool(
            name="analyze_job_match",
            description="Analyze job-person fit and match score",
            parameters=[
                MCPToolParameter("job_description", "string", "Job description content", required=True),
                MCPToolParameter("profile_id", "string", "Personal profile ID", required=True)
            ],
            handler=self._analyze_job_match_handler
        ))

    def _register_job_import_tools(self):
        """Register job post import tools."""
        # Import Job Post from URL
        self.register_tool(MCPTool(
            name="import_job_post_from_url",
            description="Import job posting from URL and create backlog task. Supported: LinkedIn, Indeed, Glassdoor, Monster, ZipRecruiter, Dice, CareerBuilder",
            parameters=[
                MCPToolParameter("url", "string", "URL of the job posting", required=True),
                MCPToolParameter("priority", "string", "Task priority", required=False,
                               enum=["low", "medium", "high", "critical"], default="medium"),
                MCPToolParameter("save_as_pdf", "boolean", "Save job post as PDF", required=False, default=False)
            ],
            handler=self._import_job_post_handler
        ))

    def _register_job_search_tools(self):
        """Register job search tools."""
        # Search Jobs
        self.register_tool(MCPTool(
            name="search_jobs",
            description="Search for job postings from multiple sources (APIs, RSS, manual URLs)",
            parameters=[
                MCPToolParameter("query", "string", "Search query text", required=False),
                MCPToolParameter("sources", "array", "Sources to search (remotive_api, rss, manual, adzuna_api)", required=False),
                MCPToolParameter("filters", "object", "Filter criteria (location, min_salary, tags, company, limit)", required=False),
                MCPToolParameter("outputs", "object", "Output options (capture_md, capture_pdf)", required=False)
            ],
            handler=self._search_jobs_handler
        ))

        # List Job Searches
        self.register_tool(MCPTool(
            name="list_job_searches",
            description="List recent job searches",
            parameters=[
                MCPToolParameter("limit", "number", "Maximum number of searches to return", required=False, default=20)
            ],
            handler=self._list_job_searches_handler
        ))

        # Get Job Search
        self.register_tool(MCPTool(
            name="get_job_search",
            description="Get details of a specific job search",
            parameters=[
                MCPToolParameter("search_id", "string", "Search ID", required=True)
            ],
            handler=self._get_job_search_handler
        ))

        # Import Jobs to Backlog
        self.register_tool(MCPTool(
            name="import_jobs_to_backlog",
            description="Import jobs from a search result into backlog as tasks",
            parameters=[
                MCPToolParameter("search_id", "string", "Search ID", required=True),
                MCPToolParameter("job_indices", "array", "Job indices to import (omit to import all)", required=False),
                MCPToolParameter("priority", "string", "Priority for imported tasks", required=False,
                               enum=["low", "medium", "high", "critical"], default="medium")
            ],
            handler=self._import_jobs_to_backlog_handler
        ))

    def _register_instruction_tools(self):
        """Register instruction management tools."""
        # Get Task Instructions
        self.register_tool(MCPTool(
            name="get_task_instructions",
            description="Get execution instructions for a specific task",
            parameters=[
                MCPToolParameter("task_id", "string", "Task ID", required=True)
            ],
            handler=self._get_task_instructions_handler
        ))

        # List Instruction Templates
        self.register_tool(MCPTool(
            name="list_instruction_templates",
            description="List all available instruction templates",
            parameters=[],
            handler=self._list_instruction_templates_handler
        ))

        # Create Instruction Template
        self.register_tool(MCPTool(
            name="create_instruction_template",
            description="Create a new instruction template",
            parameters=[
                MCPToolParameter("template_name", "string", "Template name", required=True),
                MCPToolParameter("content", "string", "Template content (markdown)", required=True),
                MCPToolParameter("version", "string", "Template version", required=False, default="1.0.0")
            ],
            handler=self._create_instruction_template_handler
        ))

    # ===== Tool Registration =====

    def register_tool(self, tool: MCPTool):
        """
        Register a tool with the MCP server.

        Args:
            tool: MCPTool instance
        """
        self.tools[tool.name] = tool
        self.logger.logger.debug(f"Registered MCP tool: {tool.name}")

    def get_available_tools(self) -> List[Dict[str, Any]]:
        """
        Get list of available tools.

        Returns:
            List of tool definitions
        """
        return [tool.to_dict() for tool in self.tools.values()]

    # ===== Message Handling =====

    def handle_message(self, message: MCPMessage) -> MCPMessage:
        """
        Handle incoming MCP message.

        Args:
            message: Incoming MCP message

        Returns:
            Response message
        """
        try:
            if message.type.value != "request":
                return MCPMessage.create_error(
                    message.id or "",
                    MCPErrorCode.INVALID_REQUEST,
                    "Invalid message type"
                )

            method = message.method
            if not method or method not in self.tools:
                return MCPMessage.create_error(
                    message.id or "",
                    MCPErrorCode.METHOD_NOT_FOUND,
                    f"Method not found: {method}"
                )

            # Execute tool
            tool = self.tools[method]
            params = message.params or {}
            result = tool.execute(**params)

            return MCPMessage.create_response(message.id or "", result)

        except ValueError as e:
            return MCPMessage.create_error(
                message.id or "",
                MCPErrorCode.INVALID_PARAMS,
                str(e)
            )
        except Exception as e:
            self.logger.log_error(e, f"Handling MCP message for {message.method}")
            return MCPMessage.create_error(
                message.id or "",
                MCPErrorCode.INTERNAL_ERROR,
                f"Internal error: {str(e)}"
            )

    def call_tool(self, tool_name: str, **params) -> Any:
        """
        Call a tool directly.

        Args:
            tool_name: Tool name
            **params: Tool parameters

        Returns:
            Tool execution result
        """
        if tool_name not in self.tools:
            raise ValueError(f"Tool not found: {tool_name}")

        return self.tools[tool_name].execute(**params)

    # ===== Task Management Tool Handlers =====

    def _create_task_handler(self, title: str, description: str = "", priority: str = "medium",
                            assignee: Optional[str] = None, tags: Optional[List[str]] = None,
                            estimated_hours: float = 0.0) -> Dict[str, Any]:
        """Handler for create_task tool."""
        task = self.backlog_manager.create_task(
            title=title,
            description=description,
            priority=TaskPriority(priority),
            assignee=assignee,
            tags=tags,
            estimated_hours=estimated_hours
        )
        return task.to_dict()

    def _get_task_handler(self, task_id: str) -> Dict[str, Any]:
        """Handler for get_task tool."""
        task = self.backlog_manager.get_task(task_id)
        if not task:
            raise ValueError(f"Task not found: {task_id}")
        return task.to_dict()

    def _update_task_handler(self, task_id: str, status: Optional[str] = None,
                            priority: Optional[str] = None, assignee: Optional[str] = None,
                            progress_notes: Optional[str] = None) -> Dict[str, Any]:
        """Handler for update_task tool."""
        updates = {}
        if status:
            updates['status'] = TaskStatus(status)
        if priority:
            updates['priority'] = TaskPriority(priority)
        if assignee:
            updates['assignee'] = assignee

        success = self.backlog_manager.update_task(task_id, **updates)

        if progress_notes and success:
            self.backlog_manager.update_status(task_id, TaskStatus(status) if status else None, progress_notes)

        return {'success': success, 'task_id': task_id}

    def _list_tasks_handler(self, status: Optional[str] = None, assignee: Optional[str] = None,
                           tags: Optional[List[str]] = None) -> Dict[str, Any]:
        """Handler for list_tasks tool."""
        tasks = self.backlog_manager.list_tasks(
            status=TaskStatus(status) if status else None,
            assignee=assignee,
            tags=tags
        )
        return {
            'count': len(tasks),
            'tasks': [task.to_dict() for task in tasks]
        }

    def _add_dependency_handler(self, task_id: str, depends_on: str) -> Dict[str, Any]:
        """Handler for add_dependency tool."""
        success = self.backlog_manager.add_dependency(task_id, depends_on)
        return {'success': success, 'task_id': task_id, 'depends_on': depends_on}

    def _start_task_handler(self, task_id: str, assignee: Optional[str] = None) -> Dict[str, Any]:
        """Handler for start_task tool."""
        success = self.backlog_manager.start_task(task_id, assignee)
        return {'success': success, 'task_id': task_id}

    def _complete_task_handler(
        self,
        task_id: str,
        match_score: Optional[float] = None,
        strengths: Optional[List[str]] = None,
        gaps: Optional[List[str]] = None,
        notes: Optional[str] = None,
        actual_hours: Optional[float] = None,
        actual_token_cost: Optional[int] = None,
        input_tokens: Optional[int] = None,
        output_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """Handler for complete_task tool."""
        completion_details: Dict[str, Any] = {}

        if actual_hours is not None:
            completion_details['actual_hours'] = actual_hours

        # Token cost tracking
        if actual_token_cost is not None:
            completion_details['actual_token_cost'] = actual_token_cost
        elif input_tokens is not None and output_tokens is not None:
            completion_details['input_tokens'] = input_tokens
            completion_details['output_tokens'] = output_tokens

        metrics: Dict[str, Any] = {}
        if match_score is not None:
            metrics['match_score'] = match_score
        if strengths:
            metrics['skills_alignment'] = strengths
            metrics.setdefault('highlights', strengths)
        if gaps:
            metrics['skills_gaps'] = gaps
        if notes:
            completion_details['notes'] = notes
            metrics.setdefault('notes', notes)

        if metrics:
            completion_details['metrics'] = metrics

        details_payload = completion_details if completion_details else None
        success = self.backlog_manager.complete_task(task_id, details_payload)

        return {'success': success, 'task_id': task_id}

    def _get_statistics_handler(self) -> Dict[str, Any]:
        """Handler for get_task_statistics tool."""
        return self.backlog_manager.get_statistics()

    # ===== Resume Tool Handlers =====

    def _create_resume_task_handler(self, title: str, job_description: str, profile_id: str,
                                    priority: str = "medium") -> Dict[str, Any]:
        """Handler for create_resume_task tool."""
        tags = ["resume-generation", "automated"]
        metadata = {
            "profile_id": profile_id,
            "type": "resume_generation"
        }

        job_path = Path(job_description)
        if job_path.exists():
            task = self.backlog_manager.create_job_profile_task(
                job_description_path=str(job_path),
                title=title,
                description=f"Generate personalized resume for profile {profile_id}",
                priority=TaskPriority(priority),
                tags=tags,
                profile_id=profile_id,
                role=title,
                metadata=metadata
            )
            return task.to_dict()

        destination = self.backlog_manager.job_description_dir / f"job_description_{uuid.uuid4().hex}.txt"
        try:
            destination.write_text(job_description)
            task = self.backlog_manager.create_job_profile_task(
                job_description_path=str(destination),
                title=title,
                description=f"Generate personalized resume for profile {profile_id}",
                priority=TaskPriority(priority),
                tags=tags,
                profile_id=profile_id,
                role=title,
                metadata=metadata
            )
            return task.to_dict()
        except Exception as exc:
            self.logger.logger.warning(
                f"Failed to persist job description text for task {title}: {exc}"
            )

        # Fallback to basic task creation with inline job description metadata
        metadata['job_description'] = job_description
        task = self.backlog_manager.create_task(
            title=title,
            description=f"Generate personalized resume for profile {profile_id}",
            priority=TaskPriority(priority),
            tags=tags,
            metadata=metadata
        )
        return task.to_dict()

    def _generate_resume_handler(self, job_description: str, profile_id: str,
                                 task_id: Optional[str] = None) -> Dict[str, Any]:
        """Handler for generate_resume tool."""
        # This would integrate with the actual resume generation logic
        # For now, return a placeholder response
        result = {
            'success': True,
            'profile_id': profile_id,
            'output_file': f"workspace/output/{profile_id}_resume.md",
            'message': "Resume generation initiated"
        }

        if task_id:
            result['task_id'] = task_id

        return result

    def _analyze_job_match_handler(self, job_description: str, profile_id: str) -> Dict[str, Any]:
        """Handler for analyze_job_match tool."""
        # This would integrate with the actual job matching logic
        # For now, return a placeholder response
        return {
            'profile_id': profile_id,
            'match_score': 85,
            'analysis': {
                'required_skills_match': 90,
                'preferred_skills_match': 75,
                'experience_level_match': 85,
                'leadership_fit': 80
            },
            'recommendation': 'GO',
            'message': 'Strong match for the position'
        }

    # ===== Job Import Tool Handlers =====

    def _import_job_post_handler(self, url: str, priority: str = "medium", 
                                 save_as_pdf: bool = False) -> Dict[str, Any]:
        """Handler for import_job_post_from_url tool."""
        # Check if URL is supported
        if not self.job_scraper.is_supported(url):
            self.logger.logger.warning(f"URL may not be supported: {url}")
        
        # Scrape the job post
        scraped_data = self.job_scraper.scrape(url)
        
        if not scraped_data.get('success'):
            return {
                'success': False,
                'error': scraped_data.get('error', 'Unknown error'),
                'url': url
            }
        
        # Extract job details
        title = scraped_data.get('title', 'Imported Job Post')
        company = scraped_data.get('company', '')
        description = scraped_data.get('description', '')
        location = scraped_data.get('location', '')
        
        # Build full description
        full_description = f"Job Posting: {title}"
        if company:
            full_description += f"\nCompany: {company}"
        if location:
            full_description += f"\nLocation: {location}"
        full_description += f"\n\nURL: {url}\n\nDescription:\n{description}"
        
        # Save job description to file
        job_desc_dir = self.backlog_manager.job_description_dir
        safe_title = "".join(c if c.isalnum() or c in (' ', '-', '_') else '' for c in title)
        job_file_name = safe_title.replace(' ', '_').lower()[:50] + f"_{uuid.uuid4().hex[:8]}.md"
        job_file_path = job_desc_dir / job_file_name
        
        try:
            job_file_path.write_text(full_description, encoding='utf-8')
            self.logger.logger.info(f"Saved job description to {job_file_path}")
        except Exception as e:
            self.logger.logger.error(f"Failed to save job description: {e}")
            return {
                'success': False,
                'error': f'Failed to save job description: {str(e)}',
                'url': url
            }
        
        # Optionally save as PDF
        pdf_path = None
        if save_as_pdf:
            pdf_path = job_file_path.with_suffix('.pdf')
            try:
                # Convert markdown to PDF using the existing conversion tools
                from tools.scripts.convert_md_to_pdf import convert_md_to_pdf
                convert_md_to_pdf(str(job_file_path), str(pdf_path))
                self.logger.logger.info(f"Saved job description PDF to {pdf_path}")
            except Exception as e:
                self.logger.logger.warning(f"Failed to save PDF: {e}")
        
        # Create backlog task
        task_description = f"Import job posting from {url}"
        if company:
            task_description += f" - {company}"
        
        task = self.backlog_manager.create_job_profile_task(
            job_description_path=str(job_file_path),
            title=title,
            description=task_description,
            priority=TaskPriority(priority),
            tags=["imported", "job-post", url.split('/')[2] if len(url.split('/')) > 2 else "website"],
            profile_id="imported",
            role=title,
            company=company,
            metadata={
                'import_source': url,
                'location': location,
                'has_pdf': pdf_path is not None and pdf_path.exists()
            }
        )
        
        return {
            'success': True,
            'task_id': task.task_id,
            'url': url,
            'title': title,
            'company': company,
            'job_description_file': str(job_file_path),
            'pdf_file': str(pdf_path) if pdf_path else None
        }

    # ===== Job Search Tool Handlers =====

    def _search_jobs_handler(
        self,
        query: str = "",
        sources: Optional[List[str]] = None,
        filters: Optional[Dict[str, Any]] = None,
        outputs: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Handler for search_jobs tool."""
        try:
            result = self.job_collector.search(
                query=query,
                filters=filters or {},
                sources=sources,
                outputs=outputs or {}
            )
            
            return {
                'success': True,
                'search_id': result.search_id,
                'job_count': len(result.jobs),
                'file_path': str(self.job_store.searches_dir / f"{result.search_id}.md"),
                'jobs': [job.to_dict() for job in result.jobs[:20]],  # Return first 20
                'errors': result.error_log
            }
        except ValueError as e:
            # LinkedIn refusal or other validation errors
            return {
                'success': False,
                'error': str(e),
                'job_count': 0,
                'jobs': [],
                'errors': []
            }
        except Exception as e:
            self.logger.log_error(e, "Job search")
            return {
                'success': False,
                'error': str(e),
                'job_count': 0,
                'jobs': [],
                'errors': []
            }

    def _list_job_searches_handler(self, limit: int = 20) -> Dict[str, Any]:
        """Handler for list_job_searches tool."""
        try:
            searches = self.job_store.list_searches(limit=limit)
            return {
                'success': True,
                'searches': [
                    {
                        'search_id': s.search_id,
                        'query': s.query,
                        'created_at': s.created_at.isoformat(),
                        'job_count': len(s.jobs),
                        'sources': s.sources
                    }
                    for s in searches
                ]
            }
        except Exception as e:
            self.logger.log_error(e, "List job searches")
            return {
                'success': False,
                'error': str(e),
                'searches': []
            }

    def _get_job_search_handler(self, search_id: str) -> Dict[str, Any]:
        """Handler for get_job_search tool."""
        try:
            result = self.job_store.load_search_result(search_id)
            
            if not result:
                return {
                    'success': False,
                    'error': f"Search not found: {search_id}"
                }
            
            return {
                'success': True,
                'search_id': result.search_id,
                'query': result.query,
                'created_at': result.created_at.isoformat(),
                'filters': result.filters,
                'sources': result.sources,
                'job_count': len(result.jobs),
                'jobs': [job.to_dict() for job in result.jobs],
                'errors': result.error_log,
                'metadata': result.metadata
            }
        except Exception as e:
            self.logger.log_error(e, f"Get job search: {search_id}")
            return {
                'success': False,
                'error': str(e)
            }

    def _import_jobs_to_backlog_handler(
        self,
        search_id: str,
        job_indices: Optional[List[int]] = None,
        priority: str = "medium"
    ) -> Dict[str, Any]:
        """Handler for import_jobs_to_backlog tool."""
        try:
            result = self.job_store.load_search_result(search_id)
            
            if not result:
                return {
                    'success': False,
                    'error': f"Search not found: {search_id}",
                    'task_ids': []
                }
            
            if not result.jobs:
                return {
                    'success': False,
                    'error': "No jobs found in search",
                    'task_ids': []
                }
            
            # Determine which jobs to import
            if job_indices:
                jobs_to_import = [result.jobs[i-1] for i in job_indices if 1 <= i <= len(result.jobs)]
            else:
                jobs_to_import = result.jobs
            
            if not jobs_to_import:
                return {
                    'success': False,
                    'error': "No valid jobs to import",
                    'task_ids': []
                }
            
            # Import each job as a task
            task_ids = []
            priority_enum = TaskPriority(priority)
            
            for job in jobs_to_import:
                try:
                    task_description = f"Job posting: {job.title} at {job.company}"
                    if job.description:
                        task_description += f"\n\n{job.description[:500]}..."
                    
                    # Build metadata with job_profile structure
                    job_profile_metadata = {
                        "company": job.company,
                        "role": job.title,
                        "status": "pending",
                        "metrics": {
                            "match_score": None,
                            "skills_alignment": [],
                            "skills_gaps": [],
                            "highlights": [],
                            "notes": ""
                        }
                    }
                    
                    task_metadata = {
                        'job_profile': job_profile_metadata,
                        'type': 'resume_generation',
                        'job_search_id': result.search_id,
                        'job_url': job.url,
                        'job_location': job.location,
                        'job_salary': job.salary,
                        'job_type': job.type,
                        'job_tags': job.tags
                    }
                    
                    task = self.backlog_manager.create_task(
                        title=f"{job.title} - {job.company}",
                        description=task_description,
                        priority=priority_enum,
                        tags=["job-search", job.source] + job.tags,
                        metadata=task_metadata
                    )
                    task_ids.append(task.task_id)
                except Exception as e:
                    self.logger.logger.error(f"Error importing job: {e}")
                    continue
            
            return {
                'success': True,
                'task_ids': task_ids,
                'message': f"Imported {len(task_ids)} jobs as tasks"
            }
        except Exception as e:
            self.logger.log_error(e, f"Import jobs to backlog: {search_id}")
            return {
                'success': False,
                'error': str(e),
                'task_ids': []
            }

    # ===== Instruction Management Tool Handlers =====

    def _get_task_instructions_handler(self, task_id: str) -> Dict[str, Any]:
        """Handler for get_task_instructions tool."""
        task = self.backlog_manager.get_task(task_id)

        if not task:
            raise ValueError(f"Task not found: {task_id}")

        # Get or generate instructions
        instructions = self.instruction_manager.get_task_instructions(task_id, task)

        return instructions

    def _list_instruction_templates_handler(self) -> Dict[str, Any]:
        """Handler for list_instruction_templates tool."""
        templates = self.instruction_manager.list_templates()

        return {
            'count': len(templates),
            'templates': templates
        }

    def _create_instruction_template_handler(
        self,
        template_name: str,
        content: str,
        version: str = "1.0.0"
    ) -> Dict[str, Any]:
        """Handler for create_instruction_template tool."""
        success = self.instruction_manager.create_template(template_name, content, version)

        return {
            'success': success,
            'template_name': template_name,
            'version': version
        }

    # ===== Workspace and File Management Tools =====

    def _register_workspace_tools(self):
        """Register workspace and file management tools."""
        # Get Workspace Status
        self.register_tool(MCPTool(
            name="get_workspace_status",
            description="Get current state of the workspace including files and tasks",
            parameters=[],
            handler=self._get_workspace_status_handler
        ))

        # Get File Contents
        self.register_tool(MCPTool(
            name="get_file_contents",
            description="Read contents of any file in the workspace",
            parameters=[
                MCPToolParameter("file_path", "string", "Relative path to file in workspace", required=True),
                MCPToolParameter("encoding", "string", "File encoding", required=False, default="utf-8")
            ],
            handler=self._get_file_contents_handler
        ))

        # List Workspace Files
        self.register_tool(MCPTool(
            name="list_workspace_files",
            description="List files in a workspace directory",
            parameters=[
                MCPToolParameter("directory", "string", "Directory path (relative to workspace)", required=False, default=""),
                MCPToolParameter("pattern", "string", "File pattern filter (e.g., '*.md')", required=False),
                MCPToolParameter("recursive", "boolean", "Recursively list files", required=False, default=False)
            ],
            handler=self._list_workspace_files_handler
        ))

        # Get Processing History
        self.register_tool(MCPTool(
            name="get_processing_history",
            description="Get processing history for a task including previous attempts",
            parameters=[
                MCPToolParameter("task_id", "string", "Task ID", required=True)
            ],
            handler=self._get_processing_history_handler
        ))

    def _get_workspace_status_handler(self) -> Dict[str, Any]:
        """Handler for get_workspace_status tool."""
        import os

        status = {
            'workspace_root': str(self.workspace_dir.absolute()),
            'directories': {},
            'task_summary': {},
            'file_counts': {}
        }

        # Check main directories
        for dir_name in ['input', 'output', 'temp', 'reports', 'backlog']:
            dir_path = self.workspace_dir / dir_name
            if dir_path.exists():
                files = list(dir_path.glob('*'))
                status['directories'][dir_name] = {
                    'exists': True,
                    'file_count': len([f for f in files if f.is_file()]),
                    'total_size_kb': sum(f.stat().st_size for f in files if f.is_file()) / 1024
                }
            else:
                status['directories'][dir_name] = {'exists': False}

        # Task summary
        stats = self.backlog_manager.get_statistics()
        status['task_summary'] = {
            'total_tasks': stats.get('total', 0),
            'by_status': stats.get('by_status', {}),
            'by_priority': stats.get('by_priority', {})
        }

        # File counts by type
        output_dir = self.workspace_dir / 'output'
        if output_dir.exists():
            status['file_counts'] = {
                'resumes_md': len(list(output_dir.glob('*.md'))),
                'resumes_pdf': len(list(output_dir.glob('*.pdf')))
            }

        reports_dir = self.workspace_dir / 'reports'
        if reports_dir.exists():
            status['file_counts']['reports'] = len(list(reports_dir.glob('*.md')))

        return status

    def _get_file_contents_handler(self, file_path: str, encoding: str = "utf-8") -> Dict[str, Any]:
        """Handler for get_file_contents tool."""
        full_path = self.workspace_dir / file_path

        if not full_path.exists():
            raise ValueError(f"File not found: {file_path}")

        if not full_path.is_file():
            raise ValueError(f"Path is not a file: {file_path}")

        # Security check: ensure the file is within workspace
        try:
            full_path.resolve().relative_to(self.workspace_dir.resolve())
        except ValueError:
            raise ValueError(f"Access denied: File is outside workspace: {file_path}")

        try:
            content = full_path.read_text(encoding=encoding)
            return {
                'success': True,
                'file_path': file_path,
                'content': content,
                'size_bytes': full_path.stat().st_size,
                'encoding': encoding
            }
        except UnicodeDecodeError:
            # Try binary read for non-text files
            content_bytes = full_path.read_bytes()
            return {
                'success': True,
                'file_path': file_path,
                'content': content_bytes.hex(),
                'size_bytes': len(content_bytes),
                'encoding': 'binary',
                'note': 'Binary file returned as hex string'
            }

    def _list_workspace_files_handler(self, directory: str = "", pattern: str = "*",
                                     recursive: bool = False) -> Dict[str, Any]:
        """Handler for list_workspace_files tool."""
        base_path = self.workspace_dir / directory if directory else self.workspace_dir

        if not base_path.exists():
            raise ValueError(f"Directory not found: {directory}")

        if not base_path.is_dir():
            raise ValueError(f"Path is not a directory: {directory}")

        # Security check
        try:
            base_path.resolve().relative_to(self.workspace_dir.resolve())
        except ValueError:
            raise ValueError(f"Access denied: Directory is outside workspace: {directory}")

        files = []
        glob_pattern = f"**/{pattern}" if recursive else pattern

        for file_path in base_path.glob(glob_pattern):
            if file_path.is_file():
                relative_path = file_path.relative_to(self.workspace_dir)
                files.append({
                    'path': str(relative_path),
                    'name': file_path.name,
                    'size_bytes': file_path.stat().st_size,
                    'modified': file_path.stat().st_mtime
                })

        return {
            'directory': directory or '.',
            'pattern': pattern,
            'recursive': recursive,
            'file_count': len(files),
            'files': sorted(files, key=lambda x: x['modified'], reverse=True)
        }

    def _get_processing_history_handler(self, task_id: str) -> Dict[str, Any]:
        """Handler for get_processing_history tool."""
        task = self.backlog_manager.get_task(task_id)
        if not task:
            raise ValueError(f"Task not found: {task_id}")

        history = {
            'task_id': task_id,
            'created_at': task.created_at.isoformat(),
            'updated_at': task.updated_at.isoformat(),
            'status_history': task.metadata.get('status_history', []),
            'attempts': task.metadata.get('attempts', 0),
            'errors': task.metadata.get('errors', []),
            'notes': task.metadata.get('notes', [])
        }

        return history

    # ===== Validation and Quality Check Tools =====

    def _register_validation_tools(self):
        """Register validation and quality check tools."""
        # Validate Outputs
        self.register_tool(MCPTool(
            name="validate_outputs",
            description="Validate if task outputs meet quality criteria",
            parameters=[
                MCPToolParameter("task_id", "string", "Task ID", required=True)
            ],
            handler=self._validate_outputs_handler
        ))

        # Check Quality Standards
        self.register_tool(MCPTool(
            name="check_quality_standards",
            description="Check if generated resume meets quality standards",
            parameters=[
                MCPToolParameter("file_path", "string", "Path to resume file", required=True),
                MCPToolParameter("checklist_type", "string", "Type of checklist to use",
                               required=False, default="standard")
            ],
            handler=self._check_quality_standards_handler
        ))

    def _validate_outputs_handler(self, task_id: str) -> Dict[str, Any]:
        """Handler for validate_outputs tool."""
        task = self.backlog_manager.get_task(task_id)
        if not task:
            raise ValueError(f"Task not found: {task_id}")

        validation_results = {
            'task_id': task_id,
            'valid': True,
            'checks': [],
            'warnings': [],
            'errors': []
        }

        # Check if output files exist
        output_dir = self.workspace_dir / 'output'
        if output_dir.exists():
            md_files = list(output_dir.glob('*.md'))
            pdf_files = list(output_dir.glob('*.pdf'))

            validation_results['checks'].append({
                'name': 'output_files_exist',
                'passed': len(md_files) > 0,
                'details': f'Found {len(md_files)} MD files, {len(pdf_files)} PDF files'
            })
        else:
            validation_results['valid'] = False
            validation_results['errors'].append('Output directory does not exist')

        # Check reports
        reports_dir = self.workspace_dir / 'reports'
        if reports_dir.exists():
            report_files = list(reports_dir.glob('*.md'))
            validation_results['checks'].append({
                'name': 'reports_generated',
                'passed': len(report_files) > 0,
                'details': f'Found {len(report_files)} report files'
            })

        # Check for match score in task
        if task.metadata.get('job_profile', {}).get('metrics', {}).get('match_score'):
            score = task.metadata['job_profile']['metrics']['match_score']
            validation_results['checks'].append({
                'name': 'match_score_available',
                'passed': True,
                'details': f'Match score: {score}'
            })
        else:
            validation_results['warnings'].append('No match score found in task metadata')

        validation_results['valid'] = validation_results['valid'] and len(validation_results['errors']) == 0

        return validation_results

    def _check_quality_standards_handler(self, file_path: str,
                                        checklist_type: str = "standard") -> Dict[str, Any]:
        """Handler for check_quality_standards tool."""
        full_path = self.workspace_dir / file_path

        if not full_path.exists():
            raise ValueError(f"File not found: {file_path}")

        content = full_path.read_text(encoding='utf-8')

        quality_checks = {
            'file_path': file_path,
            'checklist_type': checklist_type,
            'checks': [],
            'score': 0,
            'max_score': 0,
            'passed': True
        }

        # Basic quality checks
        checks = [
            ('has_epam_header', 'EPAM' in content[:500], 'Has EPAM header'),
            ('has_contact_info', '@' in content, 'Has contact information'),
            ('has_professional_summary', '## Professional Summary' in content or '## Summary' in content, 'Has professional summary'),
            ('has_work_experience', '## Work Experience' in content or '## Experience' in content, 'Has work experience section'),
            ('has_skills', '## Skills' in content or '## Technical Skills' in content, 'Has skills section'),
            ('min_length', len(content) > 1000, 'Meets minimum length (>1000 chars)'),
            ('has_bullet_points', '- ' in content or '* ' in content, 'Uses bullet points'),
            ('has_dates', any(year in content for year in map(str, range(2010, 2026))), 'Contains date information')
        ]

        for check_name, passed, description in checks:
            quality_checks['checks'].append({
                'name': check_name,
                'passed': passed,
                'description': description
            })
            quality_checks['max_score'] += 1
            if passed:
                quality_checks['score'] += 1

        quality_checks['passed'] = quality_checks['score'] == quality_checks['max_score']
        quality_checks['percentage'] = (quality_checks['score'] / quality_checks['max_score'] * 100) if quality_checks['max_score'] > 0 else 0

        return quality_checks

    # ===== Agent Capability and Discovery Tools =====

    def _register_agent_tools(self):
        """Register agent capability and discovery tools."""
        # Get Agent Capabilities
        self.register_tool(MCPTool(
            name="get_agent_capabilities",
            description="Get information about available tools, commands, and capabilities",
            parameters=[],
            handler=self._get_agent_capabilities_handler
        ))

        # Get System Information
        self.register_tool(MCPTool(
            name="get_system_info",
            description="Get system information and configuration",
            parameters=[],
            handler=self._get_system_info_handler
        ))

    def _get_agent_capabilities_handler(self) -> Dict[str, Any]:
        """Handler for get_agent_capabilities tool."""
        tools = self.get_available_tools()

        capabilities = {
            'total_tools': len(tools),
            'categories': {
                'task_management': len([t for t in tools if 'task' in t['name'].lower()]),
                'resume_generation': len([t for t in tools if 'resume' in t['name'].lower()]),
                'workspace': len([t for t in tools if 'workspace' in t['name'].lower() or 'file' in t['name'].lower()]),
                'validation': len([t for t in tools if 'validate' in t['name'].lower() or 'quality' in t['name'].lower()]),
                'agent': len([t for t in tools if 'agent' in t['name'].lower() or 'capability' in t['name'].lower()]),
                'error_handling': len([t for t in tools if 'error' in t['name'].lower() or 'retry' in t['name'].lower()])
            },
            'tools': tools,
            'llm_providers': ['cursor', 'claude', 'gemini', 'codex'],
            'supported_formats': {
                'input': ['.txt', '.md', '.pdf', '.docx'],
                'output': ['.md', '.pdf']
            }
        }

        return capabilities

    def _get_system_info_handler(self) -> Dict[str, Any]:
        """Handler for get_system_info tool."""
        import sys
        import platform

        return {
            'python_version': sys.version,
            'platform': platform.platform(),
            'workspace_root': str(self.workspace_dir.absolute()),
            'mcp_server_version': '1.0.0',
            'features': {
                'task_management': True,
                'resume_generation': True,
                'llm_integration': True,
                'mcp_support': True,
                'web_viewer': True,
                'batch_processing': True
            }
        }

    # ===== Error Handling and Retry Tools =====

    def _register_error_tools(self):
        """Register error handling and retry tools."""
        # Retry Failed Task
        self.register_tool(MCPTool(
            name="retry_failed_task",
            description="Retry a failed task with optional parameters",
            parameters=[
                MCPToolParameter("task_id", "string", "Task ID", required=True),
                MCPToolParameter("max_retries", "number", "Maximum retry attempts", required=False, default=3),
                MCPToolParameter("reset_state", "boolean", "Reset task state before retry", required=False, default=False)
            ],
            handler=self._retry_failed_task_handler
        ))

        # Get Error Context
        self.register_tool(MCPTool(
            name="get_error_context",
            description="Get detailed error information for a task",
            parameters=[
                MCPToolParameter("task_id", "string", "Task ID", required=True)
            ],
            handler=self._get_error_context_handler
        ))

        # Suggest Fixes
        self.register_tool(MCPTool(
            name="suggest_fixes",
            description="Get AI-suggested solutions for task errors",
            parameters=[
                MCPToolParameter("task_id", "string", "Task ID", required=True)
            ],
            handler=self._suggest_fixes_handler
        ))

    def _retry_failed_task_handler(self, task_id: str, max_retries: int = 3,
                                  reset_state: bool = False) -> Dict[str, Any]:
        """Handler for retry_failed_task tool."""
        task = self.backlog_manager.get_task(task_id)
        if not task:
            raise ValueError(f"Task not found: {task_id}")

        # Get current attempt count
        current_attempts = task.metadata.get('attempts', 0)

        if current_attempts >= max_retries:
            return {
                'success': False,
                'task_id': task_id,
                'message': f'Max retries ({max_retries}) exceeded',
                'attempts': current_attempts
            }

        # Update task for retry
        if reset_state:
            # Reset to todo status
            self.backlog_manager.update_task(task_id, status=TaskStatus.TODO)

        # Increment attempts
        task.metadata['attempts'] = current_attempts + 1
        task.metadata.setdefault('retry_history', []).append({
            'attempt': current_attempts + 1,
            'timestamp': str(Path(__file__).stat().st_mtime)
        })

        return {
            'success': True,
            'task_id': task_id,
            'message': f'Task queued for retry (attempt {current_attempts + 1}/{max_retries})',
            'attempts': current_attempts + 1,
            'max_retries': max_retries
        }

    def _get_error_context_handler(self, task_id: str) -> Dict[str, Any]:
        """Handler for get_error_context tool."""
        task = self.backlog_manager.get_task(task_id)
        if not task:
            raise ValueError(f"Task not found: {task_id}")

        error_context = {
            'task_id': task_id,
            'status': task.status.value,
            'errors': task.metadata.get('errors', []),
            'warnings': task.metadata.get('warnings', []),
            'last_error': task.metadata.get('last_error'),
            'attempts': task.metadata.get('attempts', 0),
            'retry_history': task.metadata.get('retry_history', []),
            'stack_trace': task.metadata.get('stack_trace'),
            'context': {
                'priority': task.priority.value,
                'assignee': task.assignee,
                'dependencies': task.dependencies,
                'estimated_hours': task.estimated_hours,
                'actual_hours': task.actual_hours
            }
        }

        return error_context

    def _suggest_fixes_handler(self, task_id: str) -> Dict[str, Any]:
        """Handler for suggest_fixes tool."""
        task = self.backlog_manager.get_task(task_id)
        if not task:
            raise ValueError(f"Task not found: {task_id}")

        suggestions = []
        errors = task.metadata.get('errors', [])

        # Analyze errors and provide suggestions
        for error in errors:
            error_str = str(error).lower()

            if 'file not found' in error_str:
                suggestions.append({
                    'type': 'file_missing',
                    'priority': 'high',
                    'suggestion': 'Ensure input files are placed in workspace/input/ directory',
                    'actions': [
                        'Check file path',
                        'Verify file exists',
                        'Check file permissions'
                    ]
                })
            elif 'permission denied' in error_str:
                suggestions.append({
                    'type': 'permission_error',
                    'priority': 'high',
                    'suggestion': 'Check file and directory permissions',
                    'actions': [
                        'Verify read/write permissions',
                        'Run with appropriate user privileges',
                        'Check directory ownership'
                    ]
                })
            elif 'timeout' in error_str or 'timed out' in error_str:
                suggestions.append({
                    'type': 'timeout',
                    'priority': 'medium',
                    'suggestion': 'Process timeout - consider increasing timeout limit',
                    'actions': [
                        'Increase timeout in configuration',
                        'Check for infinite loops',
                        'Optimize processing logic'
                    ]
                })
            elif 'dependency' in error_str:
                suggestions.append({
                    'type': 'dependency_error',
                    'priority': 'high',
                    'suggestion': 'Task dependency not satisfied',
                    'actions': [
                        'Complete dependent tasks first',
                        'Check dependency chain',
                        'Remove circular dependencies'
                    ]
                })

        # Generic suggestions if no specific errors
        if not suggestions:
            suggestions.append({
                'type': 'general',
                'priority': 'low',
                'suggestion': 'No specific errors found. Try retrying the task.',
                'actions': [
                    'Retry the task',
                    'Check task configuration',
                    'Review task logs'
                ]
            })

        return {
            'task_id': task_id,
            'suggestions_count': len(suggestions),
            'suggestions': suggestions,
            'recommended_action': suggestions[0]['suggestion'] if suggestions else 'Retry task'
        }
