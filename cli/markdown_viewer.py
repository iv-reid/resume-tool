"""
Markdown Viewer for ivai CV Processing Tool
Web-based interface for viewing and styling CV markdown files.
"""

import os
import json
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime

try:
    from flask import Flask, render_template, request, jsonify, send_file, abort
    FLASK_AVAILABLE = True
except ImportError:
    FLASK_AVAILABLE = False

from .config_manager import ConfigManager
from .logger import CVProcessorLogger
from .backlog_manager import BacklogManager
from .instruction_manager import InstructionManager
from .task_model import Task
from .workspace_utils import get_workspace_dir
from .job_search import JobCollector, JobSearchStore

class MarkdownViewer:
    """Web-based markdown viewer for CV files."""
    
    def __init__(self, config_manager: Optional[ConfigManager] = None):
        """
        Initialize markdown viewer.
        
        Args:
            config_manager: Configuration manager instance
        """
        if not FLASK_AVAILABLE:
            raise ImportError("Flask is required for the markdown viewer. Install with: pip install flask")
        
        self.config = config_manager or ConfigManager()
        self.logger = CVProcessorLogger()
        
        # Setup Flask app
        self.app = Flask(__name__, 
                        template_folder=Path(__file__).parent / 'templates',
                        static_folder=Path(__file__).parent / 'static')
        
        # Configure Flask
        self.app.config['SECRET_KEY'] = 'ivai-cv-viewer-secret-key'
        self.app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
        
        # Workspace references - use safe workspace directories
        workspace_base = get_workspace_dir()
        self.workspace_dir = workspace_base / 'output'
        self.reports_dir = workspace_base / 'reports'
        self.input_dir = workspace_base / 'input'
        self.backlog_dir = workspace_base / 'backlog'
        self.profiles_dir = workspace_base / 'profiles'

        # Ensure directories exist
        self.workspace_dir.mkdir(parents=True, exist_ok=True)
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        self.input_dir.mkdir(parents=True, exist_ok=True)
        self.profiles_dir.mkdir(parents=True, exist_ok=True)

        # BacklogManager will handle its own directory creation
        self.backlog_manager = BacklogManager()
        self.instruction_manager = InstructionManager(str(self.backlog_dir / "instructions"))
        self.job_description_dir = self.backlog_manager.job_description_dir
        
        # Job search components
        self.job_store = JobSearchStore()
        self.job_collector = JobCollector()
        
        # Setup routes
        self._setup_routes()
    
    def _setup_routes(self):
        """Setup Flask routes."""
        
        @self.app.route('/')
        def index():
            """Main viewer page."""
            return render_template('viewer.html')
        
        @self.app.route('/api/cvs')
        def list_cvs():
            """Get list of available CV files."""
            try:
                cvs = self._get_cv_list()
                return jsonify({
                    'success': True,
                    'cvs': cvs
                })
            except Exception as e:
                self.logger.logger.error(f"Error listing CVs: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @self.app.route('/api/cv/<path:filename>')
        def get_cv(filename):
            """Get CV content."""
            try:
                cv_path = self.workspace_dir / filename
                if not cv_path.exists():
                    abort(404)
                
                with open(cv_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                return jsonify({
                    'success': True,
                    'content': content,
                    'filename': filename,
                    'modified': datetime.fromtimestamp(cv_path.stat().st_mtime).isoformat()
                })
            except Exception as e:
                self.logger.logger.error(f"Error reading CV {filename}: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @self.app.route('/api/cv/<path:filename>', methods=['POST'])
        def save_cv(filename):
            """Save CV content."""
            try:
                data = request.get_json()
                if not data or 'content' not in data:
                    return jsonify({
                        'success': False,
                        'error': 'No content provided'
                    }), 400
                
                cv_path = self.workspace_dir / filename
                with open(cv_path, 'w', encoding='utf-8') as f:
                    f.write(data['content'])
                
                self.logger.logger.info(f"Saved CV: {filename}")
                return jsonify({
                    'success': True,
                    'message': 'CV saved successfully'
                })
            except Exception as e:
                self.logger.logger.error(f"Error saving CV {filename}: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @self.app.route('/api/reports')
        def list_reports():
            """Get list of available reports."""
            try:
                reports = self._get_report_list()
                return jsonify({
                    'success': True,
                    'reports': reports
                })
            except Exception as e:
                self.logger.logger.error(f"Error listing reports: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @self.app.route('/api/report/<path:filename>')
        def get_report(filename):
            """Get report content."""
            try:
                report_path = self.reports_dir / filename
                if not report_path.exists():
                    abort(404)
                
                with open(report_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                return jsonify({
                    'success': True,
                    'content': content,
                    'filename': filename,
                    'modified': datetime.fromtimestamp(report_path.stat().st_mtime).isoformat()
                })
            except Exception as e:
                self.logger.logger.error(f"Error reading report {filename}: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @self.app.route('/api/export/<path:filename>')
        def export_pdf(filename):
            """Export CV as PDF."""
            try:
                # Check if PDF already exists
                pdf_path = self.workspace_dir / filename.replace('.md', '.pdf')
                if pdf_path.exists():
                    return send_file(pdf_path, as_attachment=True)
                
                # Generate PDF
                md_path = self.workspace_dir / filename
                if not md_path.exists():
                    abort(404)
                
                # Run PDF conversion
                from tools.scripts.convert_md_to_pdf import main as convert_pdf
                import sys
                
                # Temporarily modify sys.argv for the conversion script
                original_argv = sys.argv
                sys.argv = ['convert_md_to_pdf.py', str(md_path), str(pdf_path)]
                
                try:
                    convert_pdf()
                    if pdf_path.exists():
                        return send_file(pdf_path, as_attachment=True)
                    else:
                        return jsonify({
                            'success': False,
                            'error': 'PDF generation failed'
                        }), 500
                finally:
                    sys.argv = original_argv
                    
            except Exception as e:
                self.logger.logger.error(f"Error exporting PDF {filename}: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @self.app.route('/api/styling', methods=['GET', 'POST'])
        def styling():
            """Get or update styling configuration."""
            if request.method == 'GET':
                return jsonify({
                    'success': True,
                    'styling': self._get_styling_config()
                })
            else:
                try:
                    data = request.get_json()
                    if not data:
                        return jsonify({
                            'success': False,
                            'error': 'No styling data provided'
                        }), 400
                    
                    self._update_styling_config(data)
                    return jsonify({
                        'success': True,
                        'message': 'Styling updated successfully'
                    })
                except Exception as e:
                    self.logger.logger.error(f"Error updating styling: {e}")
                    return jsonify({
                        'success': False,
                        'error': str(e)
                    }), 500

        @self.app.route('/api/tasks')
        def list_tasks():
            """List backlog tasks."""
            try:
                tasks = self.backlog_manager.list_tasks()
                summaries = [
                    self._serialize_task_summary(task)
                    for task in sorted(tasks, key=lambda t: t.updated_at, reverse=True)
                ]
                return jsonify({'success': True, 'tasks': summaries})
            except Exception as e:
                self.logger.logger.error(f"Error listing tasks: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500

        @self.app.route('/api/tasks/<task_id>')
        def get_task(task_id: str):
            """Get task details."""
            try:
                task = self.backlog_manager.get_task(task_id)
                if not task:
                    abort(404)
                detail = self._serialize_task_detail(task)
                return jsonify({'success': True, 'task': detail})
            except Exception as e:
                self.logger.logger.error(f"Error retrieving task {task_id}: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500

        @self.app.route('/api/tasks/<task_id>/instructions')
        def get_task_instructions(task_id: str):
            """Get instructions for a task."""
            try:
                task = self.backlog_manager.get_task(task_id)
                if not task:
                    abort(404)

                instructions = self.instruction_manager.get_task_instructions(task_id, task)

                instruction_file = self.instruction_manager.generated_dir / f"{task_id}-instructions.md"
                instructions['file_exists'] = instruction_file.exists()
                instructions['file_path'] = str(instruction_file) if instruction_file.exists() else instructions.get('file_path')

                return jsonify(instructions)
            except Exception as e:
                self.logger.logger.error(f"Error retrieving instructions for task {task_id}: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500

        @self.app.route('/api/tasks/<task_id>/job-description')
        def get_job_description(task_id: str):
            """Return job description content for a task."""
            try:
                task = self.backlog_manager.get_task(task_id)
                if not task:
                    abort(404)

                job_description = self._load_job_description(task)
                if not job_description:
                    return jsonify({'success': False, 'error': 'Job description not available'}), 404

                return jsonify({'success': True, 'job_description': job_description})
            except Exception as e:
                self.logger.logger.error(f"Error loading job description for task {task_id}: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500

        @self.app.route('/api/job_searches')
        def list_job_searches():
            """Get list of job searches."""
            try:
                limit = int(request.args.get('limit', 20))
                searches = self.job_store.list_searches(limit=limit)
                search_summaries = [
                    {
                        'search_id': s.search_id,
                        'query': s.query,
                        'created_at': s.created_at.isoformat(),
                        'job_count': len(s.jobs),
                        'sources': s.sources
                    }
                    for s in searches
                ]
                return jsonify({'success': True, 'searches': search_summaries})
            except Exception as e:
                self.logger.logger.error(f"Error listing job searches: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500

        @self.app.route('/api/job_searches/<search_id>')
        def get_job_search(search_id: str):
            """Get specific job search result."""
            try:
                result = self.job_store.load_search_result(search_id)
                if not result:
                    return jsonify({'success': False, 'error': f'Search not found: {search_id}'}), 404
                
                return jsonify({
                    'success': True,
                    'search_id': result.search_id,
                    'query': result.query,
                    'created_at': result.created_at.isoformat(),
                    'filters': result.filters,
                    'sources': result.sources,
                    'job_count': len(result.jobs),
                    'jobs': [job.to_dict() for job in result.jobs],
                    'errors': result.error_log
                })
            except Exception as e:
                self.logger.logger.error(f"Error loading job search {search_id}: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500

        @self.app.route('/api/job_searches/<search_id>/import', methods=['POST'])
        def import_jobs_to_backlog(search_id: str):
            """Import jobs from a search to backlog."""
            try:
                data = request.get_json() or {}
                job_indices = data.get('job_indices', [])
                priority = data.get('priority', 'medium')
                
                result = self.job_store.load_search_result(search_id)
                if not result:
                    return jsonify({'success': False, 'error': f'Search not found: {search_id}'}), 404
                
                if job_indices:
                    jobs_to_import = [result.jobs[i-1] for i in job_indices if 1 <= i <= len(result.jobs)]
                else:
                    jobs_to_import = result.jobs
                
                task_ids = []
                from .task_model import TaskPriority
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
                
                return jsonify({
                    'success': True,
                    'task_ids': task_ids,
                    'message': f"Imported {len(task_ids)} jobs as tasks"
                })
            except Exception as e:
                self.logger.logger.error(f"Error importing jobs to backlog: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500

        @self.app.route('/api/profiles')
        def list_profiles():
            """Get list of profile files."""
            try:
                profiles = self._get_profile_list()
                return jsonify({
                    'success': True,
                    'profiles': profiles
                })
            except Exception as e:
                self.logger.logger.error(f"Error listing profiles: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500

        @self.app.route('/api/profile/<path:filename>')
        def get_profile(filename: str):
            """Get profile content."""
            try:
                profile_path = self.profiles_dir / filename
                if not profile_path.exists():
                    return jsonify({'success': False, 'error': 'Profile not found'}), 404
                
                with open(profile_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                return jsonify({
                    'success': True,
                    'content': content,
                    'filename': filename,
                    'modified': datetime.fromtimestamp(profile_path.stat().st_mtime).isoformat()
                })
            except Exception as e:
                self.logger.logger.error(f"Error reading profile {filename}: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500
    
    def _get_cv_list(self) -> List[Dict[str, Any]]:
        """Get list of CV files."""
        cvs = []
        
        if not self.workspace_dir.exists():
            return cvs
        
        for file in self.workspace_dir.iterdir():
            if file.is_file() and file.suffix.lower() == '.md':
                stat = file.stat()
                cvs.append({
                    'name': file.stem,
                    'filename': file.name,
                    'path': str(file),
                    'size': stat.st_size,
                    'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    'has_pdf': (file.parent / f"{file.stem}.pdf").exists()
                })
        
        return sorted(cvs, key=lambda x: x['modified'], reverse=True)
    
    def _get_report_list(self) -> List[Dict[str, Any]]:
        """Get list of report files."""
        reports = []
        
        if not self.reports_dir.exists():
            return reports
        
        for file in self.reports_dir.iterdir():
            if file.is_file() and file.suffix.lower() == '.md':
                stat = file.stat()
                reports.append({
                    'name': file.stem,
                    'filename': file.name,
                    'path': str(file),
                    'size': stat.st_size,
                    'modified': datetime.fromtimestamp(stat.st_mtime).isoformat()
                })
        
        return sorted(reports, key=lambda x: x['modified'], reverse=True)
    
    def _get_profile_list(self) -> List[Dict[str, Any]]:
        """Get list of profile files from all profile directories."""
        profiles = []
        
        if not self.profiles_dir.exists():
            return profiles
        
        # Walk through all profile directories
        for profile_dir in self.profiles_dir.iterdir():
            if not profile_dir.is_dir():
                continue
            
            profile_name = profile_dir.name
            for file in profile_dir.iterdir():
                if file.is_file() and file.suffix.lower() == '.md':
                    stat = file.stat()
                    profiles.append({
                        'name': f"{profile_name}/{file.stem}",
                        'filename': file.name,
                        'relative_path': f"{profile_name}/{file.name}",
                        'full_path': str(file),
                        'profile': profile_name,
                        'section': file.stem,
                        'size': stat.st_size,
                        'modified': datetime.fromtimestamp(stat.st_mtime).isoformat()
                    })
        
        return sorted(profiles, key=lambda x: (x['profile'], x['section']))
    
    def _get_styling_config(self) -> Dict[str, Any]:
        """Get current styling configuration."""
        return {
            'font_family': 'Trebuchet MS, Arial, sans-serif',
            'font_size': '10pt',
            'line_height': '1.6',
            'margin': '0.75in',
            'ivai_blue': '#1e72be',
            'ivai_dark': '#2c3e50',
            'page_breaks': True,
            'professional_style': True
        }
    
    def _update_styling_config(self, styling_data: Dict[str, Any]):
        """Update styling configuration."""
        # This would typically save to a configuration file
        # For now, just log the update
        self.logger.logger.info(f"Styling configuration updated: {styling_data}")

    def _serialize_task_summary(self, task: Task) -> Dict[str, Any]:
        """Convert task to lightweight summary for UI consumption."""
        job_profile = task.metadata.get('job_profile', {}) if task.metadata else {}
        instruction_file = self.instruction_manager.generated_dir / f"{task.task_id}-instructions.md"

        return {
            'task_id': task.task_id,
            'title': task.title,
            'status': task.status.value,
            'priority': task.priority.value,
            'assignee': task.assignee,
            'tags': task.tags,
            'created_at': task.created_at.isoformat(),
            'updated_at': task.updated_at.isoformat(),
            'due_date': task.due_date.isoformat() if task.due_date else None,
            'has_job_profile': bool(job_profile),
            'company': job_profile.get('company'),
            'role': job_profile.get('role'),
            'has_instructions': instruction_file.exists(),
        }

    def _serialize_task_detail(self, task: Task) -> Dict[str, Any]:
        """Serialize detailed task information including job profile metadata."""
        task_dict = task.to_dict()
        job_profile = task.metadata.get('job_profile', {}) if task.metadata else {}

        task_dict['job_profile'] = job_profile
        task_dict['metadata'] = task.metadata
        task_dict['job_description_info'] = self._get_job_description_info(job_profile)

        instruction_file = self.instruction_manager.generated_dir / f"{task.task_id}-instructions.md"
        task_dict['instruction_file'] = str(instruction_file) if instruction_file.exists() else None

        return task_dict

    def _get_job_description_info(self, job_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Extract job description metadata from job profile."""
        description_meta = job_profile.get('job_description', {}) if job_profile else {}
        info = {}

        for key in ['title', 'summary', 'stored_path', 'text_path', 'source_path']:
            value = description_meta.get(key)
            if value:
                info[key] = value

        return info

    def _load_job_description(self, task: Task) -> Optional[Dict[str, Any]]:
        """Load job description text for a task if available."""
        job_profile = task.metadata.get('job_profile', {}) if task.metadata else {}
        description_meta = job_profile.get('job_description', {})

        if not description_meta:
            return None

        candidates = []
        text_path = description_meta.get('text_path')
        stored_path = description_meta.get('stored_path')
        source_path = description_meta.get('source_path')

        if text_path:
            candidates.append(Path(text_path))
        if stored_path:
            candidates.append(Path(stored_path))
        if source_path and source_path not in {text_path, stored_path}:
            candidates.append(Path(source_path))

        content = None
        for candidate in candidates:
            content = self._safe_read_text(candidate)
            if content:
                break

        result = {
            'title': description_meta.get('title'),
            'summary': description_meta.get('summary'),
            'content': content,
            'stored_path': stored_path,
            'text_path': text_path,
            'source_path': source_path,
        }

        return result

    def _safe_read_text(self, candidate: Path) -> Optional[str]:
        """Read text from candidate path if within permitted directories."""
        try:
            candidate_path = candidate.expanduser()
            if not candidate_path.exists() or not candidate_path.is_file():
                return None

            resolved = candidate_path.resolve()
            allowed_roots = [
                self.job_description_dir.resolve(),
                self.input_dir.resolve(),
                self.backlog_dir.resolve()
            ]

            if not any(str(resolved).startswith(str(root)) for root in allowed_roots):
                return None

            return resolved.read_text(encoding='utf-8', errors='replace')
        except Exception as exc:
            self.logger.logger.warning(f"Failed to read job description from {candidate}: {exc}")
            return None
    
    def run(self, host: str = 'localhost', port: int = 5000, debug: bool = False):
        """
        Run the markdown viewer.
        
        Args:
            host: Host to bind to
            port: Port to bind to
            debug: Enable debug mode
        """
        self.logger.logger.info(f"Starting markdown viewer on {host}:{port}")
        self.app.run(host=host, port=port, debug=debug)

# Create template files if they don't exist
def create_viewer_templates():
    """Create default template files for the viewer."""
    template_dir = Path(__file__).parent / 'templates'
    static_dir = Path(__file__).parent / 'static'
    
    # Create directories
    template_dir.mkdir(exist_ok=True)
    static_dir.mkdir(exist_ok=True)
    
    # Create viewer.html template
    viewer_template = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ivai Resume Workspace Viewer</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='viewer.css') }}">
    <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
</head>
<body>
    <div class="container">
        <header class="viewer-header">
            <div class="header-text">
                <h1>ivai Resume Workspace Viewer</h1>
                <p>Inspect generated CVs, reports, backlog tasks, and instruction flows.</p>
            </div>
            <nav class="tab-buttons">
                <button class="tab-button active" data-tab="cvs">CVs</button>
                <button class="tab-button" data-tab="reports">Reports</button>
                <button class="tab-button" data-tab="tasks">Backlog</button>
            </nav>
        </header>

        <section id="panel-cvs" class="panel active">
            <div class="panel-controls">
                <select id="cv-selector">
                    <option value="">Select a CV...</option>
                </select>
                <button id="cv-refresh">Refresh</button>
                <button id="cv-export" disabled>Export PDF</button>
                <button id="styling-btn">Styling</button>
            </div>
            <div class="panel-body">
                <article id="cv-preview" class="markdown-preview"></article>
            </div>
        </section>

        <section id="panel-reports" class="panel">
            <div class="panel-controls">
                <select id="report-selector">
                    <option value="">Select a report...</option>
                </select>
                <button id="report-refresh">Refresh</button>
            </div>
            <div class="panel-body">
                <article id="report-preview" class="markdown-preview"></article>
            </div>
        </section>

        <section id="panel-tasks" class="panel">
            <div class="panel-controls">
                <button id="task-refresh">Refresh Tasks</button>
            </div>
            <div class="task-layout">
                <aside class="task-list" id="task-list">
                    <div class="placeholder">No tasks available yet.</div>
                </aside>
                <section class="task-detail-view">
                    <div id="task-detail" class="task-detail-card">
                        <div class="placeholder">Select a task to view details.</div>
                    </div>
                    <div class="task-supplement">
                        <div class="split-section">
                            <header class="split-header">
                                <h3>Instructions</h3>
                                <button id="instruction-refresh" class="ghost-button" disabled>Reload</button>
                            </header>
                            <article id="instruction-preview" class="markdown-preview"></article>
                        </div>
                        <div class="split-section">
                            <header class="split-header">
                                <h3>Job Description</h3>
                            </header>
                            <article id="job-description" class="job-description"></article>
                        </div>
                    </div>
                </section>
            </div>
        </section>
    </div>

    <div class="styling-controls" id="styling-controls" style="display: none;">
        <h3>Styling Controls</h3>
        <div class="control-group">
            <label for="font-family">Font Family:</label>
            <select id="font-family">
                <option value="Trebuchet MS, Arial, sans-serif">Trebuchet MS</option>
                <option value="Arial, sans-serif">Arial</option>
                <option value="Times New Roman, serif">Times New Roman</option>
                <option value="Calibri, sans-serif">Calibri</option>
            </select>
        </div>
        <div class="control-group">
            <label for="font-size">Font Size:</label>
            <input type="range" id="font-size" min="8" max="14" value="10" step="0.5">
            <span id="font-size-value">10pt</span>
        </div>
        <div class="control-group">
            <label for="line-height">Line Height:</label>
            <input type="range" id="line-height" min="1.2" max="2.0" value="1.6" step="0.1">
            <span id="line-height-value">1.6</span>
        </div>
        <div class="control-group">
            <label for="margin">Margin:</label>
            <input type="range" id="margin" min="0.5" max="1.5" value="0.75" step="0.05">
            <span id="margin-value">0.75in</span>
        </div>
        <div class="control-group">
            <label>
                <input type="checkbox" id="page-breaks" checked>
                Page Breaks
            </label>
        </div>
        <div class="control-group">
            <button id="apply-styling">Apply Styling</button>
            <button id="reset-styling">Reset</button>
        </div>
    </div>

    <script src="{{ url_for('static', filename='viewer.js') }}"></script>
</body>
</html>'''
    
    with open(template_dir / 'viewer.html', 'w', encoding='utf-8') as f:
        f.write(viewer_template)
    
    # Create viewer.css
    viewer_css = '''/* ivai Workspace Viewer Styles */
:root {
    --ivai-blue: #1e72be;
    --ivai-dark: #2c3e50;
    --bg-muted: #f5f7fb;
    --border-light: #e0e6f0;
    --font-primary: 'Trebuchet MS', Arial, sans-serif;
    --font-size-base: 10pt;
    --margin-base: 0.75in;
}

* {
    box-sizing: border-box;
}

body {
    font-family: var(--font-primary);
    margin: 0;
    background: var(--bg-muted);
    color: #1c2833;
}

.container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 24px;
}

.viewer-header {
    background: #ffffff;
    border-radius: 12px;
    box-shadow: 0 12px 32px rgba(30, 114, 190, 0.12);
    padding: 24px;
    display: flex;
    justify-content: space-between;
    gap: 24px;
    flex-wrap: wrap;
}

.header-text h1 {
    color: var(--ivai-blue);
    margin: 0 0 6px 0;
    font-size: 26px;
}

.header-text p {
    margin: 0;
    color: #52606d;
    font-size: 14px;
}

.tab-buttons {
    display: flex;
    gap: 12px;
    align-items: center;
}

.tab-button {
    padding: 10px 18px;
    border-radius: 24px;
    border: 1px solid var(--border-light);
    background: #ffffff;
    color: var(--ivai-dark);
    font-size: 14px;
    cursor: pointer;
    transition: all 0.2s ease;
}

.tab-button.active {
    background: var(--ivai-blue);
    color: #ffffff;
    border-color: transparent;
    box-shadow: 0 8px 20px rgba(30, 114, 190, 0.25);
}

.panel {
    display: none;
    background: #ffffff;
    border-radius: 12px;
    box-shadow: 0 10px 24px rgba(22, 63, 102, 0.12);
    padding: 24px;
    margin-top: 24px;
}

.panel.active {
    display: block;
}

.panel-controls {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    margin-bottom: 20px;
}

.panel-controls select,
.panel-controls button {
    padding: 10px 14px;
    border-radius: 8px;
    border: 1px solid var(--border-light);
    background: #ffffff;
    font-size: 14px;
}

.panel-controls button {
    background: var(--ivai-blue);
    color: #ffffff;
    cursor: pointer;
    border-color: transparent;
    transition: background 0.2s ease;
}

.panel-controls button:disabled {
    background: #bcc7d6;
    cursor: not-allowed;
}

.panel-controls button:not(:disabled):hover {
    background: #155a9e;
}

.markdown-preview {
    max-width: 8.5in;
    margin: 0 auto;
    padding: var(--margin-base);
    font-size: var(--font-size-base);
    line-height: 1.6;
    min-height: 420px;
    background: #ffffff;
    border-radius: 8px;
    box-shadow: inset 0 0 0 1px rgba(30, 114, 190, 0.06);
}

#cv-preview {
    background: linear-gradient(180deg, #ffffff 0%, #fdfdff 100%);
}

.markdown-preview h1,
.markdown-preview h2,
.markdown-preview h3 {
    color: var(--ivai-dark);
    font-weight: 700;
}

.markdown-preview h1 {
    font-size: 18pt;
    border-bottom: 2px solid rgba(30, 114, 190, 0.2);
    padding-bottom: 12px;
    margin-bottom: 24px;
}

.markdown-preview h2 {
    font-size: 14pt;
    margin-top: 28px;
    margin-bottom: 14px;
}

.markdown-preview h3 {
    font-size: 12pt;
    margin-top: 24px;
    margin-bottom: 12px;
}

.markdown-preview ul {
    margin: 12px 0;
    padding-left: 24px;
}

.markdown-preview li {
    margin-bottom: 8px;
}

.task-layout {
    display: flex;
    gap: 24px;
    flex-wrap: wrap;
}

.task-list {
    flex: 0 0 300px;
    max-height: 70vh;
    overflow-y: auto;
    border: 1px solid var(--border-light);
    border-radius: 12px;
    background: linear-gradient(180deg, #ffffff 0%, #f8fbff 100%);
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.6);
}

.task-item {
    width: 100%;
    text-align: left;
    border: none;
    background: transparent;
    padding: 16px 18px;
    border-bottom: 1px solid rgba(30, 114, 190, 0.08);
    cursor: pointer;
    transition: background 0.15s ease;
}

.task-item:last-child {
    border-bottom: none;
}

.task-item:hover {
    background: rgba(30, 114, 190, 0.08);
}

.task-item.active {
    background: rgba(30, 114, 190, 0.15);
    box-shadow: inset 3px 0 0 var(--ivai-blue);
}

.task-item .title {
    font-weight: 600;
    margin-bottom: 6px;
    color: var(--ivai-dark);
}

.task-item .meta {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    font-size: 12px;
    color: #52606d;
}

.badge {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 2px 8px;
    border-radius: 999px;
    font-size: 11px;
    background: rgba(30, 114, 190, 0.12);
    color: var(--ivai-dark);
}

.badge.status-done {
    background: rgba(46, 204, 113, 0.18);
    color: #1e8449;
}

.badge.status-in-progress {
    background: rgba(241, 196, 15, 0.18);
    color: #9a6700;
}

.badge.status-blocked {
    background: rgba(231, 76, 60, 0.18);
    color: #c0392b;
}

.badge.priority-critical {
    background: rgba(231, 76, 60, 0.22);
    color: #a93226;
}

.badge.priority-high {
    background: rgba(241, 196, 15, 0.2);
    color: #9a6700;
}

.task-detail-view {
    flex: 1 1 0;
    display: flex;
    flex-direction: column;
    gap: 24px;
}

.task-detail-card {
    background: #ffffff;
    border-radius: 12px;
    border: 1px solid var(--border-light);
    padding: 20px 24px;
    box-shadow: 0 4px 18px rgba(22, 63, 102, 0.08);
}

.task-detail-card h2 {
    margin: 0 0 12px 0;
    color: var(--ivai-dark);
}

.task-section {
    margin-top: 18px;
}

.task-section h3 {
    margin-bottom: 8px;
    color: var(--ivai-dark);
}

.task-section ul {
    margin: 10px 0;
    padding-left: 20px;
}

.task-section p {
    margin: 0;
    color: #2f3e4d;
}

.task-meta-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 12px;
    margin-bottom: 18px;
}

.meta-item {
    display: flex;
    flex-direction: column;
    gap: 4px;
}

.meta-item span {
    font-size: 12px;
    color: #7b8794;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}

.meta-item strong {
    color: var(--ivai-dark);
    font-size: 14px;
}

.tag-list {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-top: 8px;
}

.tag {
    padding: 4px 8px;
    border-radius: 999px;
    background: rgba(30, 114, 190, 0.12);
    color: var(--ivai-dark);
    font-size: 11px;
}

.task-supplement {
    display: grid;
    gap: 20px;
    grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
}

.split-section {
    background: #ffffff;
    border-radius: 12px;
    border: 1px solid var(--border-light);
    padding: 18px 20px;
    min-height: 220px;
    box-shadow: 0 4px 18px rgba(22, 63, 102, 0.06);
}

.split-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
}

.split-header h3 {
    margin: 0;
    color: var(--ivai-dark);
    font-size: 16px;
}

.ghost-button {
    padding: 6px 10px;
    border-radius: 6px;
    border: 1px solid var(--border-light);
    background: #ffffff;
    color: var(--ivai-dark);
    cursor: pointer;
}

.ghost-button:disabled {
    opacity: 0.4;
    cursor: not-allowed;
}

.job-description {
    font-size: 13px;
    line-height: 1.6;
    color: #2f3e4d;
}

.job-description .summary {
    background: rgba(30, 114, 190, 0.08);
    border-radius: 8px;
    padding: 10px 12px;
    color: var(--ivai-dark);
}

.job-description pre {
    background: #f3f6fa;
    border-radius: 8px;
    padding: 14px;
    overflow-x: auto;
    white-space: pre-wrap;
    word-break: break-word;
}

.placeholder {
    text-align: center;
    padding: 40px 20px;
    color: #6c7a89;
}

.error {
    border: 1px solid #f5c6cb;
    background: #fdecea;
    color: #a94442;
    padding: 12px;
    border-radius: 8px;
}

.styling-controls {
    position: fixed;
    top: 24px;
    right: 24px;
    background: #ffffff;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0 16px 40px rgba(22, 63, 102, 0.18);
    z-index: 1000;
    width: 320px;
    max-height: 80vh;
    overflow-y: auto;
}

.styling-controls h3 {
    margin-top: 0;
    color: var(--ivai-blue);
}

.control-group {
    margin-bottom: 16px;
}

.control-group label {
    display: block;
    margin-bottom: 6px;
    font-weight: 600;
    color: var(--ivai-dark);
}

.control-group input,
.control-group select {
    width: 100%;
    padding: 6px;
    border: 1px solid var(--border-light);
    border-radius: 6px;
}

.control-group input[type="range"] {
    width: 70%;
    margin-right: 10px;
}

.control-group span {
    font-size: 12px;
    color: #6c7a89;
}

.control-group button {
    background: var(--ivai-blue);
    color: #ffffff;
    border: none;
    padding: 8px 12px;
    border-radius: 6px;
    cursor: pointer;
    margin-right: 10px;
}

.control-group button:hover {
    background: #155a9e;
}

@media (max-width: 960px) {
    .task-layout {
        flex-direction: column;
    }

    .task-list {
        max-height: 240px;
        flex: 1 1 auto;
    }
}

@media print {
    .viewer-header,
    .tab-buttons,
    .panel-controls,
    .task-list,
    .task-supplement,
    .styling-controls {
        display: none !important;
    }

    #panel-cvs {
        box-shadow: none;
        padding: 0;
        margin: 0;
    }

    #cv-preview {
        box-shadow: none;
        padding: 0.5in;
        border-radius: 0;
    }
}'''
    
    with open(static_dir / 'viewer.css', 'w', encoding='utf-8') as f:
        f.write(viewer_css)
    
    # Create viewer.js
    viewer_js = '''// ivai Workspace Viewer JavaScript
class WorkspaceViewer {
    constructor() {
        this.currentTab = 'cvs';
        this.currentCV = null;
        this.currentReport = null;
        this.currentTask = null;
        this.activeTaskElement = null;
        this.taskCache = [];
        this.stylingConfig = {};

        this.cacheElements();
        this.setupEventListeners();
        this.loadInitialData();
    }

    cacheElements() {
        this.tabButtons = document.querySelectorAll('.tab-button');
        this.panels = document.querySelectorAll('.panel');

        this.cvSelector = document.getElementById('cv-selector');
        this.cvRefresh = document.getElementById('cv-refresh');
        this.cvExport = document.getElementById('cv-export');
        this.cvPreview = document.getElementById('cv-preview');

        this.reportSelector = document.getElementById('report-selector');
        this.reportRefresh = document.getElementById('report-refresh');
        this.reportPreview = document.getElementById('report-preview');

        this.taskRefresh = document.getElementById('task-refresh');
        this.taskList = document.getElementById('task-list');
        this.taskDetail = document.getElementById('task-detail');
        this.instructionPreview = document.getElementById('instruction-preview');
        this.instructionRefresh = document.getElementById('instruction-refresh');
        this.jobDescription = document.getElementById('job-description');

        this.stylingControls = document.getElementById('styling-controls');
    }

    setupEventListeners() {
        this.tabButtons.forEach(button => {
            button.addEventListener('click', () => this.switchTab(button.dataset.tab));
        });

        this.cvSelector.addEventListener('change', (event) => {
            this.loadCV(event.target.value);
        });

        this.cvRefresh.addEventListener('click', () => this.loadCVs());

        this.cvExport.addEventListener('click', () => this.exportPDF());

        document.getElementById('styling-btn').addEventListener('click', () => {
            this.toggleStylingControls();
        });

        document.getElementById('apply-styling').addEventListener('click', () => {
            this.applyStyling();
        });

        document.getElementById('reset-styling').addEventListener('click', () => {
            this.resetStyling();
        });

        document.getElementById('font-size').addEventListener('input', (event) => {
            document.getElementById('font-size-value').textContent = event.target.value + 'pt';
        });

        document.getElementById('line-height').addEventListener('input', (event) => {
            document.getElementById('line-height-value').textContent = event.target.value;
        });

        document.getElementById('margin').addEventListener('input', (event) => {
            document.getElementById('margin-value').textContent = event.target.value + 'in';
        });

        this.reportSelector.addEventListener('change', (event) => {
            this.loadReport(event.target.value);
        });

        this.reportRefresh.addEventListener('click', () => this.loadReports());

        this.taskRefresh.addEventListener('click', () => this.loadTasks(true));

        this.instructionRefresh.addEventListener('click', () => {
            if (this.currentTask) {
                this.loadTaskInstructions(this.currentTask, true);
            }
        });
    }

    async loadInitialData() {
        await Promise.allSettled([
            this.loadCVs(),
            this.loadReports(),
            this.loadTasks()
        ]);

        await this.loadStylingConfig();
    }

    switchTab(tab) {
        if (!tab || tab === this.currentTab) {
            return;
        }

        this.currentTab = tab;
        this.tabButtons.forEach(button => {
            button.classList.toggle('active', button.dataset.tab === tab);
        });

        this.panels.forEach(panel => {
            panel.classList.toggle('active', panel.id === `panel-${tab}`);
        });

        if (tab === 'tasks' && this.taskCache.length === 0) {
            this.loadTasks();
        }
    }

    /* ====================== CV PANEL ====================== */
    async loadCVs() {
        try {
            const response = await fetch('/api/cvs');
            const data = await response.json();

            if (!data.success) {
                this.showError('Failed to load CVs: ' + data.error, this.cvPreview);
                return;
            }

            this.populateSelector(this.cvSelector, data.cvs, 'Select a CV...');

            if (this.currentCV) {
                const stillPresent = data.cvs.some(cv => cv.filename === this.currentCV);
                if (!stillPresent) {
                    this.currentCV = null;
                    this.cvPreview.innerHTML = '';
                    this.cvExport.disabled = true;
                }
            }
        } catch (error) {
            this.showError('Error loading CVs: ' + error.message, this.cvPreview);
        }
    }

    async loadCV(filename) {
        if (!filename) {
            this.cvPreview.innerHTML = '';
            this.cvExport.disabled = true;
            this.currentCV = null;
            return;
        }

        try {
            const response = await fetch(`/api/cv/${filename}`);
            const data = await response.json();

            if (!data.success) {
                this.showError('Failed to load CV: ' + data.error, this.cvPreview);
                return;
            }

            this.currentCV = filename;
            this.renderMarkdown(this.cvPreview, data.content);
            this.cvExport.disabled = false;
            this.applyStyling();
        } catch (error) {
            this.showError('Error loading CV: ' + error.message, this.cvPreview);
        }
    }

    async exportPDF() {
        if (!this.currentCV) {
            return;
        }

        try {
            const response = await fetch(`/api/export/${this.currentCV}`);

            if (!response.ok) {
                const error = await response.json();
                this.showError('Failed to export PDF: ' + error.error, this.cvPreview);
                return;
            }

            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const link = document.createElement('a');
            link.href = url;
            link.download = this.currentCV.replace('.md', '.pdf');
            document.body.appendChild(link);
            link.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(link);
        } catch (error) {
            this.showError('Error exporting PDF: ' + error.message, this.cvPreview);
        }
    }

    /* ====================== REPORT PANEL ====================== */
    async loadReports() {
        try {
            const response = await fetch('/api/reports');
            const data = await response.json();

            if (!data.success) {
                this.showError('Failed to load reports: ' + data.error, this.reportPreview);
                return;
            }

            this.populateSelector(this.reportSelector, data.reports, 'Select a report...');

            if (this.currentReport) {
                const stillPresent = data.reports.some(report => report.filename === this.currentReport);
                if (!stillPresent) {
                    this.currentReport = null;
                    this.reportPreview.innerHTML = '<div class="placeholder">Select a report to view its content.</div>';
                }
            }
        } catch (error) {
            this.showError('Error loading reports: ' + error.message, this.reportPreview);
        }
    }

    async loadReport(filename) {
        if (!filename) {
            this.reportPreview.innerHTML = '<div class="placeholder">Select a report to view its content.</div>';
            this.currentReport = null;
            return;
        }

        try {
            const response = await fetch(`/api/report/${filename}`);
            const data = await response.json();

            if (!data.success) {
                this.showError('Failed to load report: ' + data.error, this.reportPreview);
                return;
            }

            this.currentReport = filename;
            this.renderMarkdown(this.reportPreview, data.content);
        } catch (error) {
            this.showError('Error loading report: ' + error.message, this.reportPreview);
        }
    }

    /* ====================== TASK PANEL ====================== */
    async loadTasks(force = false) {
        if (force) {
            this.currentTask = null;
        }

        try {
            const response = await fetch('/api/tasks');
            const data = await response.json();

            if (!data.success) {
                this.showError('Failed to load tasks: ' + data.error, this.taskDetail);
                return;
            }

            this.taskCache = data.tasks || [];
            this.renderTaskList();
        } catch (error) {
            this.showError('Error loading tasks: ' + error.message, this.taskDetail);
        }
    }

    renderTaskList() {
        this.taskList.innerHTML = '';

        if (!this.taskCache.length) {
            this.taskList.innerHTML = '<div class="placeholder">No tasks available yet.</div>';
            this.clearTaskContext();
            return;
        }

        this.taskCache.forEach(task => {
            const button = document.createElement('button');
            button.className = 'task-item';
            button.dataset.taskId = task.task_id;
            button.innerHTML = this.buildTaskListItem(task);

            button.addEventListener('click', () => {
                this.selectTask(task.task_id, button);
            });

            this.taskList.appendChild(button);

            if (this.currentTask === task.task_id) {
                this.setActiveTaskElement(button);
            }
        });

        if (!this.currentTask) {
            const firstTask = this.taskCache[0];
            if (firstTask) {
                const firstButton = this.taskList.querySelector('.task-item');
                this.selectTask(firstTask.task_id, firstButton);
            }
        }
    }

    buildTaskListItem(task) {
        const statusClass = `status-${task.status}`;
        const priorityClass = `priority-${task.priority}`;

        const badges = [
            `<span class="badge ${statusClass}">${this.formatLabel(task.status)}</span>`,
            `<span class="badge ${priorityClass}">${this.formatLabel(task.priority)}</span>`
        ];

        if (task.company) {
            badges.push(`<span class="badge">${this.escapeHtml(task.company)}</span>`);
        }

        return `
            <div class="title">${this.escapeHtml(task.title)}</div>
            <div class="meta">
                ${badges.join('')}
            </div>
        `;
    }

    async selectTask(taskId, element) {
        if (!taskId || taskId === this.currentTask) {
            if (element) {
                this.setActiveTaskElement(element);
            }
            return;
        }

        this.currentTask = taskId;
        this.setActiveTaskElement(element);
        this.instructionRefresh.disabled = false;
        this.instructionRefresh.dataset.taskId = taskId;

        this.taskDetail.innerHTML = '<div class="placeholder">Loading task details...</div>';
        this.instructionPreview.innerHTML = '<div class="placeholder">Loading instructions...</div>';
        this.jobDescription.innerHTML = '<div class="placeholder">Loading job description...</div>';

        try {
            const response = await fetch(`/api/tasks/${taskId}`);
            const data = await response.json();

            if (!data.success) {
                this.showError('Failed to load task: ' + data.error, this.taskDetail);
                return;
            }

            this.renderTaskDetail(data.task);
            await Promise.allSettled([
                this.loadTaskInstructions(taskId),
                this.loadJobDescription(taskId)
            ]);
        } catch (error) {
            this.showError('Error loading task: ' + error.message, this.taskDetail);
        }
    }

    async loadTaskInstructions(taskId, force = false) {
        if (!taskId) {
            this.instructionPreview.innerHTML = '<div class="placeholder">Select a task to load instructions.</div>';
            return;
        }

        if (force) {
            this.instructionPreview.innerHTML = '<div class="placeholder">Refreshing instructions...</div>';
        }

        try {
            const response = await fetch(`/api/tasks/${taskId}/instructions`);
            const data = await response.json();

            if (!data.success) {
                this.instructionPreview.innerHTML = '<div class="error">Unable to load instructions.</div>';
                return;
            }

            if (data.instructions_markdown) {
                this.renderMarkdown(this.instructionPreview, data.instructions_markdown);
            } else {
                this.instructionPreview.innerHTML = '<div class="placeholder">No instructions available yet.</div>';
            }
        } catch (error) {
            this.instructionPreview.innerHTML = `<div class="error">Error loading instructions: ${this.escapeHtml(error.message)}</div>`;
        }
    }

    async loadJobDescription(taskId) {
        if (!taskId) {
            this.jobDescription.innerHTML = '<div class="placeholder">Select a task to view job description.</div>';
            return;
        }

        try {
            const response = await fetch(`/api/tasks/${taskId}/job-description`);
            const data = await response.json();

            if (!data.success) {
                this.jobDescription.innerHTML = '<div class="placeholder">Job description not available.</div>';
                return;
            }

            this.renderJobDescription(data.job_description);
        } catch (error) {
            this.jobDescription.innerHTML = `<div class="error">Error loading job description: ${this.escapeHtml(error.message)}</div>`;
        }
    }

    renderTaskDetail(task) {
        if (!task) {
            this.taskDetail.innerHTML = '<div class="placeholder">Task details unavailable.</div>';
            return;
        }

        const jobProfile = task.job_profile || {};
        const metrics = jobProfile.metrics || {};

        const metaItems = [
            this.metaItem('Status', this.formatLabel(task.status)),
            this.metaItem('Priority', this.formatLabel(task.priority)),
            this.metaItem('Assignee', task.assignee || 'Unassigned'),
            this.metaItem('Updated', this.formatDate(task.updated_at)),
            this.metaItem('Due Date', this.formatDate(task.due_date)),
            this.metaItem('Estimated Hours', this.formatNumber(task.estimated_hours)),
            this.metaItem('Actual Hours', this.formatNumber(task.actual_hours))
        ];

        if (jobProfile.company || jobProfile.role) {
            metaItems.push(this.metaItem('Company', jobProfile.company || '—'));
            metaItems.push(this.metaItem('Role', jobProfile.role || '—'));
        }

        const tags = (task.tags || []).map(tag => `<span class="tag">${this.escapeHtml(tag)}</span>`).join('');

        let metricsHtml = '';
        if (Object.keys(metrics).length) {
            const items = [];
            if (metrics.match_score !== undefined && metrics.match_score !== null) {
                items.push(`<li><strong>Match Score:</strong> ${this.formatNumber(metrics.match_score)}%</li>`);
            }
            if (Array.isArray(metrics.skills_alignment) && metrics.skills_alignment.length) {
                items.push(`<li><strong>Aligned:</strong> ${metrics.skills_alignment.map(item => this.escapeHtml(item)).join(', ')}</li>`);
            }
            if (Array.isArray(metrics.skills_gaps) && metrics.skills_gaps.length) {
                items.push(`<li><strong>Gaps:</strong> ${metrics.skills_gaps.map(item => this.escapeHtml(item)).join(', ')}</li>`);
            }
            if (metrics.notes) {
                items.push(`<li><strong>Notes:</strong> ${this.escapeHtml(metrics.notes)}</li>`);
            }

            if (items.length) {
                metricsHtml = `
                    <div class="task-section">
                        <h3>Completion Metrics</h3>
                        <ul>${items.join('')}</ul>
                    </div>
                `;
            }
        }

        const descriptionHtml = task.description ? `
            <div class="task-section">
                <h3>Task Description</h3>
                <p>${this.escapeHtml(task.description)}</p>
            </div>
        ` : '';

        const jobProfileSummary = jobProfile.company || jobProfile.role || jobProfile.status ? `
            <div class="task-section">
                <h3>Job Profile</h3>
                <p>
                    ${jobProfile.role ? `<strong>Role:</strong> ${this.escapeHtml(jobProfile.role)}<br>` : ''}
                    ${jobProfile.company ? `<strong>Company:</strong> ${this.escapeHtml(jobProfile.company)}<br>` : ''}
                    ${jobProfile.status ? `<strong>Status:</strong> ${this.formatLabel(jobProfile.status)}<br>` : ''}
                    ${jobProfile.profile_id ? `<strong>Profile ID:</strong> ${this.escapeHtml(jobProfile.profile_id)}` : ''}
                </p>
            </div>
        ` : '';

        this.taskDetail.innerHTML = `
            <h2>${this.escapeHtml(task.title)}</h2>
            <div class="task-meta-grid">
                ${metaItems.join('')}
            </div>
            ${tags ? `<div class="tag-list">${tags}</div>` : ''}
            ${descriptionHtml}
            ${jobProfileSummary}
            ${metricsHtml}
        `;
    }

    renderJobDescription(jobDescription) {
        if (!jobDescription) {
            this.jobDescription.innerHTML = '<div class="placeholder">Job description not available.</div>';
            return;
        }

        const segments = [];
        if (jobDescription.title) {
            segments.push(`<h4>${this.escapeHtml(jobDescription.title)}</h4>`);
        }
        if (jobDescription.summary) {
            segments.push(`<p class="summary">${this.escapeHtml(jobDescription.summary)}</p>`);
        }

        if (jobDescription.content) {
            segments.push(`<pre>${this.escapeHtml(jobDescription.content)}</pre>`);
        } else {
            segments.push('<div class="placeholder">No job description text saved yet.</div>');
        }

        const paths = [];
        if (jobDescription.stored_path) {
            paths.push(`<li><strong>Stored:</strong> ${this.escapeHtml(jobDescription.stored_path)}</li>`);
        }
        if (jobDescription.text_path) {
            paths.push(`<li><strong>Text:</strong> ${this.escapeHtml(jobDescription.text_path)}</li>`);
        }
        if (jobDescription.source_path) {
            paths.push(`<li><strong>Source:</strong> ${this.escapeHtml(jobDescription.source_path)}</li>`);
        }

        if (paths.length) {
            segments.push(`<ul>${paths.join('')}</ul>`);
        }

        this.jobDescription.innerHTML = segments.join('');
    }

    clearTaskContext() {
        this.taskDetail.innerHTML = '<div class="placeholder">Select a task to view details.</div>';
        this.instructionPreview.innerHTML = '<div class="placeholder">Instructions will appear here.</div>';
        this.jobDescription.innerHTML = '<div class="placeholder">Job description preview will appear here.</div>';
        this.instructionRefresh.disabled = true;
    }

    setActiveTaskElement(element) {
        if (this.activeTaskElement) {
            this.activeTaskElement.classList.remove('active');
        }
        if (element) {
            element.classList.add('active');
            this.activeTaskElement = element;
        }
    }

    /* ====================== STYLING HELPERS ====================== */
    toggleStylingControls() {
        if (!this.stylingControls) {
            return;
        }
        this.stylingControls.style.display = this.stylingControls.style.display === 'none' ? 'block' : 'none';
    }

    applyStyling() {
        const fontFamily = document.getElementById('font-family').value;
        const fontSize = document.getElementById('font-size').value + 'pt';
        const lineHeight = document.getElementById('line-height').value;
        const margin = document.getElementById('margin').value + 'in';
        const pageBreaks = document.getElementById('page-breaks').checked;

        if (this.cvPreview) {
            this.cvPreview.style.fontFamily = fontFamily;
            this.cvPreview.style.fontSize = fontSize;
            this.cvPreview.style.lineHeight = lineHeight;
            this.cvPreview.style.padding = margin;

            this.cvPreview.querySelectorAll('h2').forEach((heading) => {
                heading.style.pageBreakBefore = pageBreaks ? 'always' : 'auto';
            });
        }

        this.stylingConfig = {
            fontFamily,
            fontSize,
            lineHeight,
            margin,
            pageBreaks
        };

        this.saveStylingConfig();
    }

    resetStyling() {
        document.getElementById('font-family').value = 'Trebuchet MS, Arial, sans-serif';
        document.getElementById('font-size').value = '10';
        document.getElementById('line-height').value = '1.6';
        document.getElementById('margin').value = '0.75';
        document.getElementById('page-breaks').checked = true;

        document.getElementById('font-size-value').textContent = '10pt';
        document.getElementById('line-height-value').textContent = '1.6';
        document.getElementById('margin-value').textContent = '0.75in';

        this.applyStyling();
    }

    async loadStylingConfig() {
        try {
            const response = await fetch('/api/styling');
            const data = await response.json();

            if (data.success) {
                this.stylingConfig = data.styling;
                this.applyStylingConfig();
            }
        } catch (error) {
            console.log('Using default styling config');
        }
    }

    applyStylingConfig() {
        if (this.stylingConfig.fontFamily) {
            document.getElementById('font-family').value = this.stylingConfig.fontFamily;
        }
        if (this.stylingConfig.fontSize) {
            const size = parseFloat(this.stylingConfig.fontSize);
            document.getElementById('font-size').value = size;
            document.getElementById('font-size-value').textContent = size + 'pt';
        }
        if (this.stylingConfig.lineHeight) {
            document.getElementById('line-height').value = this.stylingConfig.lineHeight;
            document.getElementById('line-height-value').textContent = this.stylingConfig.lineHeight;
        }
        if (this.stylingConfig.margin) {
            const margin = parseFloat(this.stylingConfig.margin);
            document.getElementById('margin').value = margin;
            document.getElementById('margin-value').textContent = margin + 'in';
        }
        if (this.stylingConfig.pageBreaks !== undefined) {
            document.getElementById('page-breaks').checked = this.stylingConfig.pageBreaks;
        }

        this.applyStyling();
    }

    async saveStylingConfig() {
        try {
            await fetch('/api/styling', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(this.stylingConfig)
            });
        } catch (error) {
            console.log('Failed to persist styling preferences:', error);
        }
    }

    /* ====================== UTILITIES ====================== */
    populateSelector(selector, items, placeholder) {
        selector.innerHTML = `<option value="">${placeholder}</option>`;

        (items || []).forEach(item => {
            const option = document.createElement('option');
            option.value = item.filename;
            option.textContent = item.name;
            selector.appendChild(option);
        });
    }

    renderMarkdown(target, markdown) {
        if (!target) {
            return;
        }

        if (!markdown) {
            target.innerHTML = '<div class="placeholder">No content available.</div>';
            return;
        }

        target.innerHTML = marked.parse(markdown);
    }

    metaItem(label, value) {
        return `
            <div class="meta-item">
                <span>${this.escapeHtml(label)}</span>
                <strong>${this.escapeHtml(value || '—')}</strong>
            </div>
        `;
    }

    formatLabel(label) {
        if (!label) {
            return '—';
        }
        return label
            .toString()
            .replace(/[_-]/g, ' ')
            .replace(/\\b\\w/g, (char) => char.toUpperCase());
    }

    formatDate(value) {
        if (!value) {
            return 'Not set';
        }
        const date = new Date(value);
        if (Number.isNaN(date.getTime())) {
            return value;
        }
        return date.toLocaleString();
    }

    formatNumber(value) {
        if (value === undefined || value === null) {
            return '—';
        }
        const number = Number(value);
        if (Number.isNaN(number)) {
            return value;
        }
        return number % 1 === 0 ? number.toString() : number.toFixed(1);
    }

    escapeHtml(text) {
        if (!text && text !== 0) {
            return '';
        }
        return text
            .toString()
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#39;');
    }

    showError(message, target) {
        const element = target || this.cvPreview;
        if (!element) {
            return;
        }
        element.innerHTML = `<div class="error">${this.escapeHtml(message)}</div>`;
    }
}

document.addEventListener('DOMContentLoaded', () => {
    new WorkspaceViewer();
});'''
    
    with open(static_dir / 'viewer.js', 'w', encoding='utf-8') as f:
        f.write(viewer_js)

# Create templates when module is imported
if FLASK_AVAILABLE:
    create_viewer_templates()
