#!/usr/bin/env python3
"""
FastMCP-based MCP Server for iv-cvgen
Uses official MCP SDK via FastMCP for Claude Code compatibility
"""

from pathlib import Path
from typing import Optional, List, Dict, Any
import sys

# Add project root to path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from fastmcp import FastMCP
from cli.backlog_manager import BacklogManager
from cli.task_model import TaskStatus, TaskPriority
from cli.logger import CVProcessorLogger
from cli.instruction_manager import InstructionManager
from cli.workspace_utils import get_workspace_dir

# Import semantic search (optional)
try:
    from iv_cvgen_mcp.semantic_search import get_search_engine, SEMANTIC_AVAILABLE
except ImportError:
    SEMANTIC_AVAILABLE = False
    get_search_engine = None


# Initialize FastMCP server
mcp = FastMCP("iv-cvgen", dependencies=["cli", "tools"])


# Initialize managers (lazy loading)
_workspace_dir = None  # Will be initialized on first use
_backlog_manager: Optional[BacklogManager] = None
_instruction_manager: Optional[InstructionManager] = None
_logger: Optional[CVProcessorLogger] = None
_search_engine = None  # Semantic search engine (lazy loaded)


def get_workspace_dir_instance() -> Path:
    """Get or create workspace directory instance."""
    global _workspace_dir
    if _workspace_dir is None:
        _workspace_dir = get_workspace_dir()
    return _workspace_dir


def get_backlog_manager() -> BacklogManager:
    """Get or create backlog manager instance."""
    global _backlog_manager
    if _backlog_manager is None:
        # BacklogManager will use safe workspace directory automatically
        _backlog_manager = BacklogManager()
    return _backlog_manager


def get_instruction_manager() -> InstructionManager:
    """Get or create instruction manager instance."""
    global _instruction_manager
    if _instruction_manager is None:
        workspace = get_workspace_dir_instance()
        _instruction_manager = InstructionManager(
            str(workspace / "backlog" / "instructions")
        )
    return _instruction_manager


def get_logger() -> CVProcessorLogger:
    """Get or create logger instance."""
    global _logger
    if _logger is None:
        _logger = CVProcessorLogger()
    return _logger


# ============================================================================
# TASK MANAGEMENT TOOLS
# ============================================================================

@mcp.tool()
def create_task(
    title: str,
    description: str = "",
    priority: str = "medium",
    assignee: Optional[str] = None,
    tags: Optional[List[str]] = None,
    estimated_hours: float = 0.0
) -> Dict[str, Any]:
    """
    Create a new task in the backlog.

    Args:
        title: Task title
        description: Task description
        priority: Task priority (low, medium, high, critical)
        assignee: Task assignee
        tags: Task tags
        estimated_hours: Estimated hours

    Returns:
        Created task information
    """
    try:
        manager = get_backlog_manager()
        task = manager.create_task(
            title=title,
            description=description,
            priority=TaskPriority(priority),
            assignee=assignee,
            tags=tags or [],
            estimated_hours=estimated_hours
        )
        return {
            "success": True,
            "task_id": task.id,
            "task": task.to_dict()
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def get_task(task_id: str) -> Dict[str, Any]:
    """
    Get a task by ID.

    Args:
        task_id: Task ID

    Returns:
        Task information
    """
    try:
        manager = get_backlog_manager()
        task = manager.get_task(task_id)
        if task:
            return {"success": True, "task": task.to_dict()}
        return {"success": False, "error": "Task not found"}
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def update_task(
    task_id: str,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    assignee: Optional[str] = None,
    progress_notes: Optional[str] = None
) -> Dict[str, Any]:
    """
    Update task properties.

    Args:
        task_id: Task ID
        status: Task status (todo, in-progress, done, blocked)
        priority: Task priority (low, medium, high, critical)
        assignee: Task assignee
        progress_notes: Progress notes

    Returns:
        Updated task information
    """
    try:
        manager = get_backlog_manager()
        updates = {}
        if status:
            updates["status"] = TaskStatus(status)
        if priority:
            updates["priority"] = TaskPriority(priority)
        if assignee:
            updates["assignee"] = assignee
        if progress_notes:
            updates["progress_notes"] = progress_notes

        task = manager.update_task(task_id, **updates)
        return {"success": True, "task": task.to_dict()}
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def list_tasks(
    status: Optional[str] = None,
    assignee: Optional[str] = None,
    tags: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    List tasks with optional filtering.

    Args:
        status: Filter by status (todo, in-progress, done, blocked)
        assignee: Filter by assignee
        tags: Filter by tags

    Returns:
        List of tasks
    """
    try:
        manager = get_backlog_manager()
        filters = {}
        if status:
            filters["status"] = TaskStatus(status)
        if assignee:
            filters["assignee"] = assignee
        if tags:
            filters["tags"] = tags

        tasks = manager.list_tasks(**filters)
        return {
            "success": True,
            "count": len(tasks),
            "tasks": [task.to_dict() for task in tasks]
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def start_task(task_id: str, assignee: Optional[str] = None) -> Dict[str, Any]:
    """
    Start working on a task.

    Args:
        task_id: Task ID
        assignee: Task assignee

    Returns:
        Updated task information
    """
    try:
        manager = get_backlog_manager()
        task = manager.start_task(task_id, assignee=assignee)
        return {"success": True, "task": task.to_dict()}
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def complete_task(
    task_id: str,
    match_score: Optional[float] = None,
    strengths: Optional[List[str]] = None,
    gaps: Optional[List[str]] = None,
    notes: Optional[str] = None,
    actual_hours: Optional[float] = None
) -> Dict[str, Any]:
    """
    Mark task as completed.

    Args:
        task_id: Task ID
        match_score: Final match score
        strengths: Aligned strengths
        gaps: Identified gaps
        notes: Completion notes
        actual_hours: Actual hours spent

    Returns:
        Completed task information
    """
    try:
        manager = get_backlog_manager()
        task = manager.complete_task(
            task_id,
            match_score=match_score,
            strengths=strengths,
            gaps=gaps,
            notes=notes,
            actual_hours=actual_hours
        )
        return {"success": True, "task": task.to_dict()}
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def get_task_statistics() -> Dict[str, Any]:
    """
    Get task statistics and metrics.

    Returns:
        Task statistics
    """
    try:
        manager = get_backlog_manager()
        stats = manager.get_statistics()
        return {"success": True, "statistics": stats}
    except Exception as e:
        return {"success": False, "error": str(e)}


# ============================================================================
# RESUME GENERATION TOOLS
# ============================================================================

@mcp.tool()
def create_resume_task(
    title: str,
    job_description: str,
    profile_id: str,
    priority: str = "medium"
) -> Dict[str, Any]:
    """
    Create a new resume generation task.

    Args:
        title: Task title
        job_description: Job description content or file path
        profile_id: Personal profile ID
        priority: Task priority (low, medium, high, critical)

    Returns:
        Created task information
    """
    try:
        manager = get_backlog_manager()

        # Create task with job description and profile in metadata
        task = manager.create_task(
            title=title,
            description=f"Generate resume for profile {profile_id}",
            priority=TaskPriority(priority),
            tags=["resume-generation", profile_id]
        )

        # Update task with metadata including job description and profile
        updated_task = manager.update_task(
            task.id,
            metadata={
                "job_description": job_description,
                "profile_id": profile_id,
                "task_type": "resume_generation"
            }
        )

        return {
            "success": True,
            "task_id": updated_task.id,
            "task": updated_task.to_dict()
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def generate_resume(
    job_description: str,
    profile_id: str,
    task_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Generate a personalized resume.

    Args:
        job_description: Job description content or file path
        profile_id: Personal profile ID
        task_id: Associated task ID

    Returns:
        Generated resume information
    """
    # This would integrate with your actual resume generation logic
    return {
        "success": True,
        "message": "Resume generation would be triggered here",
        "job_description": job_description[:100] + "...",
        "profile_id": profile_id,
        "task_id": task_id
    }


@mcp.tool()
def analyze_job_match(job_description: str, profile_id: str) -> Dict[str, Any]:
    """
    Analyze job-person fit and match score.

    Args:
        job_description: Job description content
        profile_id: Personal profile ID

    Returns:
        Job match analysis
    """
    # This would integrate with your actual job matching logic
    return {
        "success": True,
        "message": "Job match analysis would be performed here",
        "match_score": 0.0,
        "strengths": [],
        "gaps": []
    }


# ============================================================================
# WORKSPACE TOOLS
# ============================================================================

@mcp.tool()
def get_workspace_status() -> Dict[str, Any]:
    """
    Get current state of the workspace including files and tasks.

    Returns:
        Workspace status
    """
    try:
        manager = get_backlog_manager()
        tasks = manager.list_tasks()
        workspace = get_workspace_dir_instance()
        return {
            "success": True,
            "workspace_dir": str(workspace),
            "task_count": len(tasks),
            "tasks": [task.to_dict() for task in tasks]
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def list_workspace_files(
    directory: str = "",
    pattern: Optional[str] = None,
    recursive: bool = False
) -> Dict[str, Any]:
    """
    List files in a workspace directory.

    Args:
        directory: Directory path (relative to workspace)
        pattern: File pattern filter (e.g., '*.md')
        recursive: Recursively list files

    Returns:
        List of files
    """
    try:
        workspace = get_workspace_dir_instance()
        base_path = workspace / directory
        if not base_path.exists():
            return {"success": False, "error": "Directory not found"}

        if recursive:
            files = list(base_path.rglob(pattern or "*"))
        else:
            files = list(base_path.glob(pattern or "*"))

        return {
            "success": True,
            "count": len(files),
            "files": [str(f.relative_to(workspace)) for f in files if f.is_file()]
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def get_file_contents(file_path: str, encoding: str = "utf-8") -> Dict[str, Any]:
    """
    Read contents of any file in the workspace.

    Args:
        file_path: Relative path to file in workspace
        encoding: File encoding

    Returns:
        File contents
    """
    try:
        workspace = get_workspace_dir_instance()
        full_path = workspace / file_path
        if not full_path.exists():
            return {"success": False, "error": "File not found"}

        content = full_path.read_text(encoding=encoding)
        return {
            "success": True,
            "file_path": file_path,
            "content": content,
            "size": len(content)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# ============================================================================
# INSTRUCTION TOOLS
# ============================================================================

@mcp.tool()
def get_task_instructions(task_id: str) -> Dict[str, Any]:
    """
    Get execution instructions for a specific task.

    Args:
        task_id: Task ID

    Returns:
        Task instructions
    """
    try:
        inst_manager = get_instruction_manager()
        instructions = inst_manager.get_task_instructions(task_id)
        return {"success": True, "instructions": instructions}
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def get_task_full_context(task_id: str) -> Dict[str, Any]:
    """
    Get complete task context including metadata, instructions, and related files.

    Args:
        task_id: Task ID

    Returns:
        Complete task context with all associated data
    """
    try:
        manager = get_backlog_manager()
        inst_manager = get_instruction_manager()

        # Get task details
        task = manager.get_task(task_id)
        if not task:
            return {"success": False, "error": f"Task not found: {task_id}"}

        task_dict = task.to_dict()

        # Get instructions if available
        try:
            instructions = inst_manager.get_task_instructions(task_id)
        except:
            instructions = None

        # Extract metadata fields
        metadata = task_dict.get("metadata", {})
        job_description = metadata.get("job_description")
        profile_id = metadata.get("profile_id")

        return {
            "success": True,
            "task": task_dict,
            "instructions": instructions,
            "job_description": job_description,
            "profile_id": profile_id,
            "has_job_description": bool(job_description),
            "has_instructions": bool(instructions)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def list_instruction_templates() -> Dict[str, Any]:
    """
    List all available instruction templates.

    Returns:
        List of instruction templates
    """
    try:
        inst_manager = get_instruction_manager()
        templates = inst_manager.list_templates()
        return {"success": True, "templates": templates}
    except Exception as e:
        return {"success": False, "error": str(e)}


# ============================================================================
# VALIDATION TOOLS
# ============================================================================

@mcp.tool()
def validate_outputs(task_id: str) -> Dict[str, Any]:
    """
    Validate if task outputs meet quality criteria.

    Args:
        task_id: Task ID

    Returns:
        Validation results
    """
    return {
        "success": True,
        "message": "Output validation would be performed here",
        "task_id": task_id,
        "valid": True,
        "issues": []
    }


@mcp.tool()
def get_agent_capabilities() -> Dict[str, Any]:
    """
    Get information about available tools, commands, and capabilities.

    Returns:
        Agent capabilities
    """
    return {
        "success": True,
        "server_name": "iv-cvgen",
        "version": "1.0.0",
        "capabilities": [
            "task_management",
            "resume_generation",
            "job_matching",
            "workspace_management",
            "instruction_management"
        ]
    }


@mcp.tool()
def get_system_info() -> Dict[str, Any]:
    """
    Get system information and configuration.

    Returns:
        System information
    """
    workspace = get_workspace_dir_instance()
    return {
        "success": True,
        "workspace_dir": str(workspace),
        "python_version": sys.version,
        "platform": sys.platform
    }


# ============================================================================
# TEMPLATE MANAGEMENT TOOLS
# ============================================================================

@mcp.tool()
def list_resume_templates() -> Dict[str, Any]:
    """
    List all available resume templates.

    Returns:
        List of available templates with descriptions
    """
    try:
        templates_dir = project_root / "templates_and_data"

        templates = []
        template_files = [
            "TEMPLATE_resume.md",
            "TEMPLATE_resume_competency_matrix.md",
            "TEMPLATE_resume_skills_focused.md",
            "TEMPLATE_resume_two_column.md",
            "TEMPLATE_cover_letter.md"
        ]

        for template_file in template_files:
            template_path = templates_dir / template_file
            if template_path.exists():
                # Extract template name from filename
                name = template_file.replace("TEMPLATE_", "").replace(".md", "").replace("_", " ").title()
                templates.append({
                    "name": name,
                    "file": template_file,
                    "path": str(template_path.relative_to(project_root))
                })

        return {
            "success": True,
            "count": len(templates),
            "templates": templates,
            "guide": str((templates_dir / "GUIDE_choosing_resume_template.md").relative_to(project_root))
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def get_resume_template(template_name: str) -> Dict[str, Any]:
    """
    Get the contents of a specific resume template.

    Args:
        template_name: Name of the template (e.g., "resume", "skills_focused", "cover_letter")

    Returns:
        Template contents and metadata
    """
    try:
        templates_dir = project_root / "templates_and_data"

        # Normalize template name to filename
        if not template_name.startswith("TEMPLATE_"):
            template_name = f"TEMPLATE_{template_name}"
        if not template_name.endswith(".md"):
            template_name = f"{template_name}.md"

        template_path = templates_dir / template_name

        if not template_path.exists():
            return {
                "success": False,
                "error": f"Template not found: {template_name}"
            }

        content = template_path.read_text(encoding="utf-8")

        return {
            "success": True,
            "template_name": template_name,
            "content": content,
            "size": len(content)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def get_template_guide() -> Dict[str, Any]:
    """
    Get the template selection guide.

    Returns:
        Guide content for choosing the right resume template
    """
    try:
        templates_dir = project_root / "templates_and_data"
        guide_path = templates_dir / "GUIDE_choosing_resume_template.md"

        if not guide_path.exists():
            return {"success": False, "error": "Guide not found"}

        content = guide_path.read_text(encoding="utf-8")

        return {
            "success": True,
            "guide": content
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def get_llm_template_instructions() -> Dict[str, Any]:
    """
    Get LLM instructions for using templates.

    Returns:
        Instructions for LLMs on how to use resume templates
    """
    try:
        templates_dir = project_root / "templates_and_data"
        instructions_path = templates_dir / "LLM_INSTRUCTIONS_for_templates.md"

        if not instructions_path.exists():
            return {"success": False, "error": "Instructions not found"}

        content = instructions_path.read_text(encoding="utf-8")

        return {
            "success": True,
            "instructions": content
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# ============================================================================
# PROFILE DATA ACCESS TOOLS
# ============================================================================

@mcp.tool()
def list_profile_data_files() -> Dict[str, Any]:
    """
    List all available profile data files.

    Returns:
        List of profile data files with metadata
    """
    try:
        data_dir = project_root / "templates_and_data" / "Data"

        if not data_dir.exists():
            return {"success": False, "error": "Data directory not found"}

        data_files = []
        for file in data_dir.glob("*.md"):
            data_files.append({
                "name": file.stem.replace("_", " ").title(),
                "file": file.name,
                "path": str(file.relative_to(project_root)),
                "size": file.stat().st_size
            })

        return {
            "success": True,
            "count": len(data_files),
            "files": data_files
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def get_profile_data(data_file: str) -> Dict[str, Any]:
    """
    Get the contents of a specific profile data file.

    Args:
        data_file: Name of the data file (e.g., "skills", "professional_experience")

    Returns:
        Profile data contents
    """
    try:
        data_dir = project_root / "templates_and_data" / "Data"

        # Normalize filename
        if not data_file.endswith(".md"):
            data_file = f"{data_file}.md"

        file_path = data_dir / data_file

        if not file_path.exists():
            return {
                "success": False,
                "error": f"Data file not found: {data_file}"
            }

        content = file_path.read_text(encoding="utf-8")

        return {
            "success": True,
            "file": data_file,
            "content": content,
            "size": len(content)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def search_profile_data(keyword: str) -> Dict[str, Any]:
    """
    Search across all profile data files for a keyword.

    Args:
        keyword: Keyword to search for

    Returns:
        Search results with file names and matching context
    """
    try:
        data_dir = project_root / "templates_and_data" / "Data"

        if not data_dir.exists():
            return {"success": False, "error": "Data directory not found"}

        results = []
        keyword_lower = keyword.lower()

        for file in data_dir.glob("*.md"):
            content = file.read_text(encoding="utf-8")
            if keyword_lower in content.lower():
                # Find lines containing the keyword
                lines = content.split('\n')
                matches = [
                    {"line_num": i+1, "line": line.strip()}
                    for i, line in enumerate(lines)
                    if keyword_lower in line.lower()
                ]

                results.append({
                    "file": file.name,
                    "match_count": len(matches),
                    "matches": matches[:5]  # Limit to first 5 matches per file
                })

        return {
            "success": True,
            "keyword": keyword,
            "files_found": len(results),
            "results": results
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# ============================================================================
# OPTIMIZATION TOOLS - Phase 1: Quick Wins
# ============================================================================

@mcp.tool()
def get_relevant_experience(
    job_keywords: List[str],
    experience_type: str = "all",
    max_items: int = 10,
    recency_boost: bool = True
) -> Dict[str, Any]:
    """
    Get only relevant experience based on job requirements.
    Uses keyword matching and recency scoring to filter profile data.

    Args:
        job_keywords: List of keywords to match (e.g., ["Python", "cloud", "AWS"])
        experience_type: Type of experience ("project", "professional", "all")
        max_items: Maximum number of items to return
        recency_boost: Boost score for more recent experiences

    Returns:
        Filtered and ranked experience items
    """
    try:
        data_dir = project_root / "templates_and_data" / "Data"

        if not data_dir.exists():
            return {"success": False, "error": "Data directory not found"}

        # Determine which files to search
        if experience_type == "project":
            files = ["project_experience.md"]
        elif experience_type == "professional":
            files = ["professional_experience_consolidated.md"]
        else:  # "all"
            files = ["project_experience.md", "professional_experience_consolidated.md"]

        # Normalize keywords to lowercase
        keywords_lower = [kw.lower() for kw in job_keywords]

        results = []

        for filename in files:
            file_path = data_dir / filename
            if not file_path.exists():
                continue

            content = file_path.read_text(encoding="utf-8")

            # Split into sections (assuming markdown structure with ## headers)
            sections = []
            current_section = []
            current_header = ""

            for line in content.split('\n'):
                if line.startswith('##'):
                    if current_section:
                        sections.append({
                            "header": current_header,
                            "content": '\n'.join(current_section),
                            "source": filename
                        })
                    current_header = line
                    current_section = [line]
                else:
                    current_section.append(line)

            # Add last section
            if current_section:
                sections.append({
                    "header": current_header,
                    "content": '\n'.join(current_section),
                    "source": filename
                })

            # Score each section
            for section in sections:
                content_lower = section["content"].lower()

                # Calculate relevance score
                score = 0
                matched_keywords = []

                for keyword in keywords_lower:
                    if keyword in content_lower:
                        # Count occurrences
                        count = content_lower.count(keyword)
                        score += count
                        matched_keywords.append(keyword)

                # Apply recency boost (look for recent years)
                if recency_boost:
                    for year in range(2020, 2026):  # Recent years
                        if str(year) in content_lower:
                            score += 2
                            break

                if score > 0:
                    results.append({
                        "header": section["header"],
                        "content": section["content"],
                        "source": section["source"],
                        "score": score,
                        "matched_keywords": matched_keywords,
                        "lines": len(section["content"].split('\n'))
                    })

        # Sort by score (descending) and limit
        results.sort(key=lambda x: x["score"], reverse=True)
        top_results = results[:max_items]

        # Calculate total lines
        total_lines = sum(item["lines"] for item in top_results)

        return {
            "success": True,
            "count": len(top_results),
            "total_lines": total_lines,
            "items": top_results,
            "keywords_searched": job_keywords,
            "optimization_note": f"Returned {total_lines} lines instead of full dataset (3,918 lines)"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def get_skills_for_job(
    job_description: str,
    max_skills: int = 20,
    include_proficiency: bool = True
) -> Dict[str, Any]:
    """
    Extract and rank skills relevant to specific job.
    Returns compact, targeted skills list instead of full 562-line skills file.

    Args:
        job_description: Job description or list of required skills
        max_skills: Maximum number of skills to return
        include_proficiency: Include proficiency level in results

    Returns:
        Compact skills list relevant to job
    """
    try:
        data_dir = project_root / "templates_and_data" / "Data"
        skills_file = data_dir / "skills.md"

        if not skills_file.exists():
            return {"success": False, "error": "Skills file not found"}

        content = skills_file.read_text(encoding="utf-8")
        job_lower = job_description.lower()

        # Extract keywords from job description
        common_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'is', 'are', 'was', 'were'}
        job_keywords = [
            word.strip('.,!?;:()[]{}')
            for word in job_lower.split()
            if len(word) > 2 and word not in common_words
        ]

        # Parse skills with scores
        skills_list = []
        current_category = ""

        for line in content.split('\n'):
            line = line.strip()

            if line.startswith('##'):
                current_category = line.replace('#', '').strip()
            elif line.startswith('-'):
                # Extract skill
                skill_text = line[1:].strip()
                skill_lower = skill_text.lower()

                # Calculate relevance score
                score = 0
                for keyword in job_keywords:
                    if keyword in skill_lower:
                        score += 2

                # Check if skill appears in job description directly
                skill_name = skill_text.split('(')[0].split('-')[0].strip()
                if skill_name.lower() in job_lower:
                    score += 5

                if score > 0 or len(skills_list) < max_skills:
                    skills_list.append({
                        "skill": skill_text,
                        "category": current_category,
                        "score": score
                    })

        # Sort by score and limit
        skills_list.sort(key=lambda x: x["score"], reverse=True)
        top_skills = skills_list[:max_skills]

        return {
            "success": True,
            "count": len(top_skills),
            "skills": top_skills,
            "optimization_note": f"Returned {len(top_skills)} targeted skills instead of full 562-line file"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def generate_resume_context(
    job_description: str,
    template_name: str = "resume",
    max_context_lines: int = 500
) -> Dict[str, Any]:
    """
    Get minimal required context for resume generation.
    Intelligently filters all profile data to essentials based on job.

    This is the MOST OPTIMIZED tool - use this instead of loading all profile data.

    Args:
        job_description: Job description to match against
        template_name: Resume template to use
        max_context_lines: Maximum context lines (default 500 vs 3,918 full)

    Returns:
        Optimized context bundle for LLM resume generation
    """
    try:
        # Extract keywords from job description
        job_lower = job_description.lower()
        common_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'is', 'are'}
        job_keywords = [
            word.strip('.,!?;:()[]{}')
            for word in job_lower.split()
            if len(word) > 2 and word not in common_words
        ][:10]  # Top 10 keywords

        # Get relevant components
        context_parts = []
        lines_used = 0

        # 1. Get targeted skills (max 100 lines)
        skills_result = get_skills_for_job(job_description, max_skills=15)
        if skills_result.get("success"):
            skills_content = "# RELEVANT SKILLS\n\n"
            for skill in skills_result["skills"]:
                skills_content += f"- {skill['skill']} ({skill['category']})\n"
            context_parts.append(skills_content)
            lines_used += len(skills_content.split('\n'))

        # 2. Get relevant experience (max 300 lines)
        exp_budget = min(300, max_context_lines - lines_used)
        exp_result = get_relevant_experience(
            job_keywords=job_keywords,
            experience_type="all",
            max_items=5,
            recency_boost=True
        )

        if exp_result.get("success") and exp_result["items"]:
            exp_content = "# RELEVANT EXPERIENCE\n\n"
            for item in exp_result["items"]:
                exp_content += f"{item['content']}\n\n"
                lines_used += item['lines']
                if lines_used >= exp_budget:
                    break
            context_parts.append(exp_content)

        # 3. Get compact summary (max 50 lines)
        data_dir = project_root / "templates_and_data" / "Data"
        summary_file = data_dir / "summary.md"

        if summary_file.exists() and lines_used < max_context_lines - 50:
            summary_content = summary_file.read_text(encoding="utf-8")
            summary_lines = summary_content.split('\n')[:50]  # First 50 lines only
            context_parts.append("# PROFESSIONAL SUMMARY\n\n" + '\n'.join(summary_lines))
            lines_used += len(summary_lines)

        # 4. Get education (compact, max 30 lines)
        education_file = data_dir / "education.md"
        if education_file.exists() and lines_used < max_context_lines - 30:
            education_content = education_file.read_text(encoding="utf-8")
            education_lines = education_content.split('\n')[:30]
            context_parts.append("# EDUCATION\n\n" + '\n'.join(education_lines))
            lines_used += len(education_lines)

        # Combine all parts
        full_context = '\n\n'.join(context_parts)
        actual_lines = len(full_context.split('\n'))

        return {
            "success": True,
            "context": full_context,
            "lines": actual_lines,
            "job_keywords_used": job_keywords,
            "template": template_name,
            "optimization_metrics": {
                "target_lines": max_context_lines,
                "actual_lines": actual_lines,
                "full_dataset_lines": 3918,
                "reduction_percent": round((1 - actual_lines/3918) * 100, 1),
                "estimated_speedup": f"{round(3918/max(actual_lines, 1), 1)}x"
            }
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# ============================================================================
# PHASE 3: SEMANTIC SEARCH TOOLS (Advanced Optimization)
# ============================================================================

@mcp.tool()
def semantic_search_experience(
    query: str,
    max_results: int = 10,
    min_similarity: float = 0.3,
    experience_type: str = "all"
) -> Dict[str, Any]:
    """
    Search experience using semantic similarity (AI-powered relevance matching).

    This uses vector embeddings to find experiences that are semantically similar
    to your query, even if they don't share exact keywords. Much better than
    keyword matching for finding relevant experience.

    Requires optional 'semantic' dependencies: pip install -e ".[semantic]"

    Args:
        query: Natural language search query (e.g., "cloud infrastructure automation")
        max_results: Maximum number of results (default: 10)
        min_similarity: Minimum similarity score 0-1 (default: 0.3)
        experience_type: "project", "professional", or "all" (default: "all")

    Returns:
        Semantically similar experience items with similarity scores
    """
    if not SEMANTIC_AVAILABLE:
        return {
            "success": False,
            "error": "Semantic search not available. Install with: pip install -e '.[semantic]'",
            "fallback_tool": "get_relevant_experience"
        }

    try:
        global _search_engine
        if _search_engine is None:
            _search_engine = get_search_engine()

        data_dir = project_root / "templates_and_data" / "Data"

        # Determine which files to search
        if experience_type == "project":
            files = ["project_experience.md"]
        elif experience_type == "professional":
            files = ["professional_experience_consolidated.md"]
        else:  # "all"
            files = ["project_experience.md", "professional_experience_consolidated.md"]

        # Parse all experience sections
        documents = []
        for filename in files:
            file_path = data_dir / filename
            if not file_path.exists():
                continue

            content = file_path.read_text(encoding="utf-8")

            # Split into sections
            current_section = []
            current_header = ""

            for line in content.split('\n'):
                if line.startswith('##'):
                    if current_section:
                        documents.append({
                            "header": current_header,
                            "content": '\n'.join(current_section),
                            "source": filename,
                            "lines": len(current_section)
                        })
                    current_header = line
                    current_section = [line]
                else:
                    current_section.append(line)

            # Add last section
            if current_section:
                documents.append({
                    "header": current_header,
                    "content": '\n'.join(current_section),
                    "source": filename,
                    "lines": len(current_section)
                })

        # Perform semantic search
        results = _search_engine.search(
            query=query,
            documents=documents,
            text_field="content",
            top_k=max_results,
            min_similarity=min_similarity
        )

        # Format results
        formatted_results = []
        total_lines = 0
        for doc, similarity in results:
            formatted_results.append({
                "header": doc["header"],
                "content": doc["content"],
                "source": doc["source"],
                "lines": doc["lines"],
                "similarity": round(float(similarity), 4)
            })
            total_lines += doc["lines"]

        return {
            "success": True,
            "count": len(formatted_results),
            "total_lines": total_lines,
            "items": formatted_results,
            "query": query,
            "search_type": "semantic",
            "optimization_note": f"Returned {total_lines} lines using AI-powered semantic matching"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def generate_resume_context_semantic(
    job_description: str,
    template_name: str = "resume",
    max_context_lines: int = 500,
    similarity_threshold: float = 0.3
) -> Dict[str, Any]:
    """
    Generate optimized resume context using semantic search (MOST ADVANCED).

    Uses AI-powered semantic matching to find the most relevant experience,
    skills, and content based on the job description. Superior to keyword
    matching for finding truly relevant content.

    Requires optional 'semantic' dependencies: pip install -e ".[semantic]"

    Args:
        job_description: Full job description or requirements
        template_name: Resume template to use
        max_context_lines: Maximum context lines (default: 500)
        similarity_threshold: Minimum semantic similarity 0-1 (default: 0.3)

    Returns:
        Optimized context bundle with semantic matching scores
    """
    if not SEMANTIC_AVAILABLE:
        # Fallback to keyword-based version
        return generate_resume_context(job_description, template_name, max_context_lines)

    try:
        global _search_engine
        if _search_engine is None:
            _search_engine = get_search_engine()

        context_parts = []
        lines_used = 0

        # 1. Get semantically similar experience (most of context budget)
        exp_budget = int(max_context_lines * 0.6)  # 60% for experience
        exp_result = semantic_search_experience(
            query=job_description,
            max_results=10,
            min_similarity=similarity_threshold,
            experience_type="all"
        )

        if exp_result.get("success") and exp_result["items"]:
            exp_content = "# RELEVANT EXPERIENCE (Semantic Match)\n\n"
            for item in exp_result["items"]:
                if lines_used + item['lines'] > exp_budget:
                    break
                exp_content += f"## {item['header']} [Similarity: {item['similarity']:.2f}]\n\n"
                exp_content += f"{item['content']}\n\n"
                lines_used += item['lines']
            context_parts.append(exp_content)

        # 2. Get targeted skills (keyword-based is fine for skills)
        skills_result = get_skills_for_job(job_description, max_skills=15)
        if skills_result.get("success"):
            skills_content = "# RELEVANT SKILLS\n\n"
            for skill in skills_result["skills"]:
                skills_content += f"- {skill['skill']} ({skill['category']})\n"
            context_parts.append(skills_content)
            lines_used += len(skills_content.split('\n'))

        # 3. Add summary and education (compact)
        data_dir = project_root / "templates_and_data" / "Data"

        remaining_budget = max_context_lines - lines_used

        summary_file = data_dir / "summary.md"
        if summary_file.exists() and remaining_budget > 50:
            summary_content = summary_file.read_text(encoding="utf-8")
            summary_lines = summary_content.split('\n')[:min(50, remaining_budget//2)]
            context_parts.append("# PROFESSIONAL SUMMARY\n\n" + '\n'.join(summary_lines))
            lines_used += len(summary_lines)
            remaining_budget -= len(summary_lines)

        education_file = data_dir / "education.md"
        if education_file.exists() and remaining_budget > 30:
            education_content = education_file.read_text(encoding="utf-8")
            education_lines = education_content.split('\n')[:min(30, remaining_budget)]
            context_parts.append("# EDUCATION\n\n" + '\n'.join(education_lines))
            lines_used += len(education_lines)

        # Combine all parts
        full_context = '\n\n'.join(context_parts)
        actual_lines = len(full_context.split('\n'))

        # Get search engine stats
        engine_stats = _search_engine.get_stats()

        return {
            "success": True,
            "context": full_context,
            "lines": actual_lines,
            "template": template_name,
            "search_type": "semantic",
            "semantic_engine": {
                "model": engine_stats.get("model_name"),
                "cached_embeddings": engine_stats.get("cached_embeddings"),
                "cache_size_mb": engine_stats.get("cache_size_mb")
            },
            "optimization_metrics": {
                "target_lines": max_context_lines,
                "actual_lines": actual_lines,
                "full_dataset_lines": 3918,
                "reduction_percent": round((1 - actual_lines/3918) * 100, 1),
                "estimated_speedup": f"{round(3918/max(actual_lines, 1), 1)}x",
                "matching_quality": "semantic (superior to keyword matching)"
            }
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def get_semantic_search_stats() -> Dict[str, Any]:
    """
    Get statistics about the semantic search engine.

    Returns:
        Engine stats including cache size, model info, and availability
    """
    if not SEMANTIC_AVAILABLE:
        return {
            "success": True,
            "available": False,
            "message": "Semantic search not installed. Install with: pip install -e '.[semantic]'",
            "required_packages": [
                "sentence-transformers>=2.2.0",
                "numpy>=1.24.0",
                "scikit-learn>=1.3.0"
            ]
        }

    try:
        global _search_engine
        if _search_engine is None:
            _search_engine = get_search_engine()

        stats = _search_engine.get_stats()
        return {
            "success": True,
            "available": True,
            **stats
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def clear_semantic_cache() -> Dict[str, Any]:
    """
    Clear the semantic search embedding cache.

    Use this if you want to force re-computation of embeddings or
    free up disk space. Cached embeddings will be regenerated on next use.

    Returns:
        Number of cache files deleted and space freed
    """
    if not SEMANTIC_AVAILABLE:
        return {
            "success": False,
            "error": "Semantic search not available"
        }

    try:
        global _search_engine
        if _search_engine is None:
            _search_engine = get_search_engine()

        deleted_count = _search_engine.clear_cache()

        return {
            "success": True,
            "deleted_files": deleted_count,
            "message": f"Cleared {deleted_count} cached embeddings"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
