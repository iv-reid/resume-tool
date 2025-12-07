#!/usr/bin/env python3
"""
Personalized Resume Generation Tool - Main CLI Interface
Unified command-line interface for personalized resume generation and job match analysis.
"""

import argparse
import sys
import os
import json
from pathlib import Path
from typing import List, Dict, Any

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from cli.config_manager import ConfigManager
from cli.batch_processor import PersonalizedResumeProcessor
from cli.profile_manager import PersonalProfileManager
from cli.logger import CVProcessorLogger
from cli.progress_tracker import ProgressTracker
from cli.markdown_viewer import MarkdownViewer
from cli.backlog_manager import BacklogManager
from cli.task_model import TaskStatus, TaskPriority
from cli.job_post_scraper import JobPostScraper
from cli.job_search import JobCollector, JobSearchStore
from tools.scripts.cleanup_files import main as cleanup_workspace

class PersonalizedResumeCLI:
    """Main CLI class for Personalized Resume Generation Tool."""
    
    def __init__(self):
        self.config_manager = ConfigManager()
        self.logger = CVProcessorLogger()
        self.resume_processor = PersonalizedResumeProcessor(self.config_manager)
        self.profile_manager = PersonalProfileManager(self.config_manager)
        self.backlog_manager = BacklogManager()
        self.job_scraper = JobPostScraper()
        self.job_collector = JobCollector()
        self.job_store = JobSearchStore()
        self.llm_launcher = self.resume_processor.llm_launcher
    
    def generate_resume_command(self, args):
        """Handle the 'generate-resume' command."""
        self.logger.logger.info("Starting personalized resume generation workflow")
        
        input_dir = Path(args.input_dir)
        output_dir = Path(args.output_dir)
        
        # Validate input directory
        if not input_dir.exists():
            self.logger.logger.error(f"Input directory does not exist: {input_dir}")
            return 1
        
        # Clean workspace if requested
        if args.cleanup:
            self.logger.logger.info("Cleaning workspace before processing")
            cleanup_workspace()
        
        # Find job description and personal CV files
        job_description = self._find_job_description(input_dir)
        personal_cv = self._find_personal_cv(input_dir)
        
        if not job_description:
            self.logger.logger.error("No job description found in input directory")
            return 1
        
        if not personal_cv:
            self.logger.logger.error("No personal CV found in input directory")
            return 1
        
        self.logger.log_processing_start(job_description.name, 1)  # Single person
        
        try:
            # Check if LLM processing is requested
            if hasattr(args, 'llm_provider') and args.llm_provider:
                # Use LLM processing
                self.logger.logger.info(f"Using LLM processing with provider: {args.llm_provider}")
                results = self.resume_processor.process_with_llm(
                    job_description, personal_cv, args.llm_provider, 
                    wait_for_completion=not getattr(args, 'no_wait', False)
                )
                
                if 'error' in results:
                    self.logger.log_error(Exception(results['error']), "LLM processing")
                    return 1
                
                if results['status'] == 'completed':
                    self.logger.logger.info("LLM processing completed successfully")
                    return 0
                elif results['status'] == 'launched':
                    self.logger.logger.info("LLM launched successfully. Processing in progress...")
                    return 0
                else:
                    self.logger.logger.error(f"LLM processing failed: {results.get('message', 'Unknown error')}")
                    return 1
            else:
                # Use traditional processing
                total_steps = 5  # 5 steps for single CV
                progress = ProgressTracker(total_steps)
                
                results = self.resume_processor.process_personalized_resume(job_description, personal_cv, progress)
                
                # Log results
                for cv_name, result in results.items():
                    if 'error' in result:
                        self.logger.log_error(Exception(result['error']), f"Processing {cv_name}")
                    else:
                        score = result.get('score', 0)
                        status = result.get('status', 'Unknown')
                        self.logger.log_cv_completed(cv_name, score, status)
                
                progress.complete()
                self.logger.logger.info("Personalized resume generation completed successfully")
                return 0
            
        except Exception as e:
            self.logger.log_error(e, "Personalized resume generation")
            return 1
    
    def convert_command(self, args):
        """Handle the 'convert' command."""
        input_file = Path(args.input_file)
        output_file = Path(args.output_file)
        
        if not input_file.exists():
            self.logger.logger.error(f"Input file does not exist: {input_file}")
            return 1
        
        # Determine conversion type based on file extensions
        input_ext = input_file.suffix.lower()
        output_ext = output_file.suffix.lower()
        
        try:
            if input_ext == '.docx' and output_ext == '.md':
                from tools.scripts.convert_docx_to_md import main as convert_docx
                convert_docx()
            elif input_ext == '.pdf' and output_ext == '.md':
                from tools.scripts.convert_pdf_to_md import main as convert_pdf
                convert_pdf()
            elif input_ext == '.txt' and output_ext == '.md':
                from tools.scripts.convert_txt_to_md import main as convert_txt
                convert_txt()
            elif input_ext == '.md' and output_ext == '.pdf':
                from tools.scripts.convert_md_to_pdf import main as convert_md
                convert_md()
            else:
                self.logger.logger.error(f"Unsupported conversion: {input_ext} to {output_ext}")
                return 1
            
            self.logger.logger.info(f"Successfully converted {input_file} to {output_file}")
            return 0
            
        except Exception as e:
            self.logger.log_error(e, f"Converting {input_file}")
            return 1
    
    def cleanup_command(self, args):
        """Handle the 'cleanup' command."""
        try:
            cleanup_workspace()
            self.logger.logger.info("Workspace cleanup completed")
            return 0
        except Exception as e:
            self.logger.log_error(e, "Workspace cleanup")
            return 1
    
    def viewer_command(self, args):
        """Handle the 'viewer' command."""
        try:
            viewer = MarkdownViewer()
            self.logger.logger.info(f"Starting markdown viewer on {args.host}:{args.port}")
            viewer.run(host=args.host, port=args.port, debug=args.debug)
            return 0
        except Exception as e:
            self.logger.log_error(e, "Starting markdown viewer")
            return 1
    
    def validate_command(self, args):
        """Handle the 'validate' command."""
        try:
            from cli.config_validator import ConfigValidator
            validator = ConfigValidator()
            
            config_path = args.config or "config.yaml"
            if validator.validate_config(config_path):
                self.logger.logger.info("Configuration validation passed")
                return 0
            else:
                self.logger.logger.error("Configuration validation failed")
                return 1
                
        except Exception as e:
            self.logger.log_error(e, "Configuration validation")
            return 1
    
    def profile_command(self, args):
        """Handle the 'profile' command."""
        try:
            if args.action == 'create':
                return self._create_profile_command(args)
            elif args.action == 'list':
                return self._list_profiles_command(args)
            elif args.action == 'show':
                return self._show_profile_command(args)
            elif args.action == 'update':
                return self._update_profile_command(args)
            elif args.action == 'delete':
                return self._delete_profile_command(args)
            else:
                self.logger.logger.error(f"Unknown profile action: {args.action}")
                return 1
                
        except Exception as e:
            self.logger.log_error(e, "Profile management")
            return 1
    
    def _create_profile_command(self, args):
        """Create a new personal profile."""
        cv_path = Path(args.cv_file)
        if not cv_path.exists():
            self.logger.logger.error(f"CV file does not exist: {cv_path}")
            return 1
        
        profile_id = self.profile_manager.create_profile(cv_path, args.name)
        print(f"Created profile: {profile_id}")
        return 0
    
    def _list_profiles_command(self, args):
        """List all personal profiles."""
        profiles = self.profile_manager.list_profiles()
        
        if not profiles:
            print("No profiles found.")
            return 0
        
        print("Personal Profiles:")
        print("=" * 50)
        for profile in profiles:
            print(f"ID: {profile['profile_id']}")
            print(f"Name: {profile['profile_name']}")
            print(f"Created: {profile['created_at']}")
            print(f"Applications: {profile['applications_count']}")
            print("-" * 30)
        
        return 0
    
    def _show_profile_command(self, args):
        """Show profile details."""
        profile_data = self.profile_manager.get_profile(args.profile_id)
        if not profile_data:
            self.logger.logger.error(f"Profile not found: {args.profile_id}")
            return 1
        
        print(f"Profile: {profile_data['profile_name']}")
        print(f"ID: {profile_data['profile_id']}")
        print(f"Created: {profile_data['created_at']}")
        print(f"Last Updated: {profile_data['last_updated']}")
        print(f"Applications: {len(profile_data.get('application_history', []))}")
        
        return 0
    
    def _update_profile_command(self, args):
        """Update profile preferences."""
        updates = {}
        
        if args.preferences:
            # Parse preferences from JSON string
            import json
            try:
                preferences = json.loads(args.preferences)
                updates['preferences'] = preferences
            except json.JSONDecodeError:
                self.logger.logger.error("Invalid JSON format for preferences")
                return 1
        
        success = self.profile_manager.update_profile(args.profile_id, updates)
        if success:
            print(f"Updated profile: {args.profile_id}")
            return 0
        else:
            self.logger.logger.error(f"Failed to update profile: {args.profile_id}")
            return 1
    
    def _delete_profile_command(self, args):
        """Delete a profile."""
        success = self.profile_manager.delete_profile(args.profile_id)
        if success:
            print(f"Deleted profile: {args.profile_id}")
            return 0
        else:
            self.logger.logger.error(f"Failed to delete profile: {args.profile_id}")
            return 1

    def backlog_command(self, args):
        """Handle the 'backlog' command."""
        try:
            if args.action == 'create':
                return self._create_task_command(args)
            elif args.action == 'list':
                return self._list_tasks_command(args)
            elif args.action == 'show':
                return self._show_task_command(args)
            elif args.action == 'update':
                return self._update_task_command(args)
            elif args.action == 'delete':
                return self._delete_task_command(args)
            elif args.action == 'start':
                return self._start_task_command(args)
            elif args.action == 'complete':
                return self._complete_task_command(args)
            elif args.action == 'assign':
                return self._assign_task_command(args)
            elif args.action == 'depends':
                return self._add_dependency_command(args)
            elif args.action == 'stats':
                return self._task_stats_command(args)
            elif args.action == 'import':
                return self._import_job_post_command(args)
            elif args.action == 'generate':
                return self._generate_from_task_command(args)
            else:
                self.logger.logger.error(f"Unknown backlog action: {args.action}")
                return 1
        except Exception as e:
            self.logger.log_error(e, "Backlog management")
            return 1

    def _create_task_command(self, args):
        """Create a new task."""
        from datetime import datetime

        priority = TaskPriority(args.priority) if args.priority else TaskPriority.MEDIUM
        tags = [tag.strip() for tag in args.tags.split(',') if tag.strip()] if args.tags else []
        due_date = datetime.fromisoformat(args.due_date) if args.due_date else None

        estimated_hours = args.estimated_hours if args.estimated_hours is not None else 0.0

        if args.job_description:
            task = self.backlog_manager.create_job_profile_task(
                job_description_path=args.job_description,
                title=args.title,
                description=args.description or "",
                priority=priority,
                assignee=args.assignee,
                tags=tags,
                due_date=due_date,
                estimated_hours=estimated_hours,
                profile_id=args.profile_id,
                company=args.company,
                role=args.role or args.title,
            )
        else:
            task = self.backlog_manager.create_task(
                title=args.title,
                description=args.description or "",
                priority=priority,
                assignee=args.assignee,
                tags=tags,
                due_date=due_date,
                estimated_hours=estimated_hours
            )

        print(f"Created task: {task.task_id}")
        print(f"Title: {task.title}")
        print(f"Priority: {task.priority.value}")
        return 0

    def _list_tasks_command(self, args):
        """List tasks with optional filtering."""
        status = TaskStatus(args.status) if args.status else None
        priority = TaskPriority(args.priority) if args.priority else None
        tags = args.tags.split(',') if args.tags else None

        tasks = self.backlog_manager.list_tasks(
            status=status,
            priority=priority,
            assignee=args.assignee,
            tags=tags
        )

        if not tasks:
            print("No tasks found.")
            return 0

        print(f"\nFound {len(tasks)} task(s):\n")
        print(f"{'ID':<25} {'Title':<40} {'Status':<15} {'Priority':<10} {'Assignee':<15}")
        print("-" * 110)

        for task in tasks:
            print(f"{task.task_id:<25} {task.title[:38]:<40} {task.status.value:<15} {task.priority.value:<10} {task.assignee or 'Unassigned':<15}")

        return 0

    def _show_task_command(self, args):
        """Show detailed task information."""
        task = self.backlog_manager.get_task(args.task_id)

        if not task:
            self.logger.logger.error(f"Task not found: {args.task_id}")
            return 1

        print(f"\nTask Details:")
        print(f"=" * 60)
        print(f"ID: {task.task_id}")
        print(f"Title: {task.title}")
        print(f"Status: {task.status.value}")
        print(f"Priority: {task.priority.value}")
        print(f"Assignee: {task.assignee or 'Unassigned'}")
        print(f"Created: {task.created_at.isoformat()}")
        print(f"Updated: {task.updated_at.isoformat()}")
        if task.due_date:
            print(f"Due Date: {task.due_date.date().isoformat()}")
        print(f"Estimated Hours: {task.estimated_hours}")
        print(f"Actual Hours: {task.actual_hours}")

        if task.tags:
            print(f"\nTags: {', '.join(task.tags)}")

        if task.dependencies:
            print(f"\nDependencies: {', '.join(task.dependencies)}")

        if task.subtasks:
            print(f"\nSubtasks: {', '.join(task.subtasks)}")

        if task.description:
            print(f"\nDescription:\n{task.description}")

        if task.metadata.get('job_profile'):
            jp = task.metadata['job_profile']
            print("\nJob Profile Metadata:")
            print(f"  Role: {jp.get('role') or 'Unknown'}")
            if jp.get('company'):
                print(f"  Company: {jp.get('company')}")
            if jp.get('profile_id'):
                print(f"  Linked Profile: {jp.get('profile_id')}")
            jd_meta = jp.get('job_description', {})
            if jd_meta.get('stored_path'):
                print(f"  Job Description: {jd_meta.get('stored_path')}")
            if jd_meta.get('summary'):
                print("  Summary:")
                print(f"    {jd_meta.get('summary')}")
            metrics = jp.get('metrics', {})
            if metrics:
                print("  Metrics:")
                if metrics.get('match_score') is not None:
                    print(f"    Match Score: {metrics.get('match_score')}")
                if metrics.get('skills_alignment'):
                    print(f"    Alignment: {', '.join(metrics.get('skills_alignment'))}")
                if metrics.get('skills_gaps'):
                    print(f"    Gaps: {', '.join(metrics.get('skills_gaps'))}")
                if metrics.get('notes'):
                    print(f"    Notes: {metrics.get('notes')}")
        elif task.metadata:
            print("\nMetadata:")
            print(json.dumps(task.metadata, indent=2))

        return 0

    def _update_task_command(self, args):
        """Update task properties."""
        updates = {}

        if args.status:
            updates['status'] = TaskStatus(args.status)
        if args.priority:
            updates['priority'] = TaskPriority(args.priority)
        if args.assignee:
            updates['assignee'] = args.assignee
        if args.description:
            updates['description'] = args.description

        success = self.backlog_manager.update_task(args.task_id, **updates)

        if success:
            print(f"Updated task: {args.task_id}")
            return 0
        else:
            self.logger.logger.error(f"Failed to update task: {args.task_id}")
            return 1

    def _delete_task_command(self, args):
        """Delete a task."""
        success = self.backlog_manager.delete_task(args.task_id)

        if success:
            print(f"Deleted task: {args.task_id}")
            return 0
        else:
            self.logger.logger.error(f"Failed to delete task: {args.task_id}")
            return 1

    def _start_task_command(self, args):
        """Start working on a task."""
        success = self.backlog_manager.start_task(args.task_id, args.assignee)

        if success:
            print(f"Started task: {args.task_id}")
            return 0
        else:
            self.logger.logger.error(f"Failed to start task: {args.task_id}")
            return 1

    def _complete_task_command(self, args):
        """Mark task as completed."""
        completion_details: Dict[str, Any] = {}

        if args.actual_hours is not None:
            completion_details['actual_hours'] = args.actual_hours

        metrics: Dict[str, Any] = {}
        if args.score is not None:
            metrics['match_score'] = args.score
        if args.strengths:
            strengths = [item.strip() for item in args.strengths.split(',') if item.strip()]
            metrics['skills_alignment'] = strengths
            metrics.setdefault('highlights', strengths)
        if args.gaps:
            gaps = [item.strip() for item in args.gaps.split(',') if item.strip()]
            metrics['skills_gaps'] = gaps
        if args.completion_notes:
            completion_details['notes'] = args.completion_notes
            metrics.setdefault('notes', args.completion_notes)

        if metrics:
            completion_details['metrics'] = metrics

        details_payload = completion_details if completion_details else None
        success = self.backlog_manager.complete_task(args.task_id, details_payload)

        if success:
            print(f"Completed task: {args.task_id}")
            return 0
        else:
            self.logger.logger.error(f"Failed to complete task: {args.task_id}")
            return 1

    def _assign_task_command(self, args):
        """Assign a task to someone."""
        success = self.backlog_manager.update_task(args.task_id, assignee=args.assignee)

        if success:
            print(f"Assigned task {args.task_id} to {args.assignee}")
            return 0
        else:
            self.logger.logger.error(f"Failed to assign task: {args.task_id}")
            return 1

    def _add_dependency_command(self, args):
        """Add a dependency between tasks."""
        success = self.backlog_manager.add_dependency(args.task_id, args.depends_on)

        if success:
            print(f"Added dependency: {args.task_id} depends on {args.depends_on}")
            return 0
        else:
            self.logger.logger.error(f"Failed to add dependency")
            return 1

    def _task_stats_command(self, args):
        """Show task statistics."""
        stats = self.backlog_manager.get_statistics()

        print("\nTask Statistics:")
        print("=" * 60)
        print(f"Total Tasks: {stats['total']}")
        print(f"\nBy Status:")
        for status, count in stats['by_status'].items():
            print(f"  {status}: {count}")

        print(f"\nBy Priority:")
        for priority, count in stats['by_priority'].items():
            print(f"  {priority}: {count}")

        if stats['by_assignee']:
            print(f"\nBy Assignee:")
            for assignee, count in stats['by_assignee'].items():
                print(f"  {assignee}: {count}")

        print(f"\nTime Tracking:")
        print(f"  Total Estimated Hours: {stats['total_estimated_hours']:.1f}")
        print(f"  Total Actual Hours: {stats['total_actual_hours']:.1f}")

        return 0

    def _import_job_post_command(self, args):
        """Import job post from URL and create backlog task."""
        if not args.url:
            self.logger.logger.error("URL is required for import action")
            print("Error: URL is required for import action")
            print("Usage: python main.py backlog import --url <job-post-url> [--priority <priority>] [--save-as-pdf]")
            return 1

        # Check if URL is supported
        if not self.job_scraper.is_supported(args.url):
            self.logger.logger.warning(f"URL may not be fully supported: {args.url}")

        # Scrape the job post
        self.logger.logger.info(f"Importing job post from URL: {args.url}")
        print(f"\nImporting job post from: {args.url}")
        scraped_data = self.job_scraper.scrape(args.url)

        if not scraped_data.get('success'):
            error_msg = scraped_data.get('error', 'Unknown error')
            self.logger.logger.error(f"Failed to scrape job post: {error_msg}")
            print(f"\nError: Failed to import job post - {error_msg}")
            return 1

        # Extract job details
        title = scraped_data.get('title', 'Imported Job Post')
        company = scraped_data.get('company', '')
        description = scraped_data.get('description', '')
        location = scraped_data.get('location', '')

        print(f"\nSuccessfully scraped job post:")
        print(f"  Title: {title}")
        if company:
            print(f"  Company: {company}")
        if location:
            print(f"  Location: {location}")

        # Build full description
        full_description = f"Job Posting: {title}"
        if company:
            full_description += f"\nCompany: {company}"
        if location:
            full_description += f"\nLocation: {location}"
        full_description += f"\n\nURL: {args.url}\n\nDescription:\n{description}"

        # Save job description to file
        job_desc_dir = self.backlog_manager.job_description_dir
        import uuid
        safe_title = "".join(c if c.isalnum() or c in (' ', '-', '_') else '' for c in title)
        job_file_name = safe_title.replace(' ', '_').lower()[:50] + f"_{uuid.uuid4().hex[:8]}.md"
        job_file_path = job_desc_dir / job_file_name

        try:
            job_file_path.write_text(full_description, encoding='utf-8')
            self.logger.logger.info(f"Saved job description to {job_file_path}")
            print(f"\nSaved job description to: {job_file_path}")
        except Exception as e:
            self.logger.logger.error(f"Failed to save job description: {e}")
            print(f"\nError: Failed to save job description - {e}")
            return 1

        # Optionally save as PDF
        pdf_path = None
        if args.save_as_pdf:
            pdf_path = job_file_path.with_suffix('.pdf')
            try:
                # Convert markdown to PDF
                from tools.scripts.convert_md_to_pdf import convert_md_to_pdf
                convert_md_to_pdf(str(job_file_path), str(pdf_path))
                self.logger.logger.info(f"Saved job description PDF to {pdf_path}")
                print(f"Saved job description PDF to: {pdf_path}")
            except Exception as e:
                self.logger.logger.warning(f"Failed to save PDF: {e}")
                print(f"Warning: Failed to save PDF - {e}")

        # Create backlog task
        task_description = f"Import job posting from {args.url}"
        if company:
            task_description += f" - {company}"

        # Extract domain for tag
        import urllib.parse
        parsed = urllib.parse.urlparse(args.url)
        domain = parsed.netloc.replace('www.', '') if parsed.netloc else "website"

        priority = TaskPriority(args.priority) if args.priority else TaskPriority.MEDIUM
        
        task = self.backlog_manager.create_job_profile_task(
            job_description_path=str(job_file_path),
            title=title,
            description=task_description,
            priority=priority,
            tags=["imported", "job-post", domain],
            profile_id="imported",
            role=title,
            company=company,
            metadata={
                'import_source': args.url,
                'location': location,
                'has_pdf': pdf_path is not None and pdf_path.exists()
            }
        )

        print(f"\n✅ Successfully created task: {task.task_id}")
        print(f"   Title: {task.title}")
        print(f"   Priority: {task.priority.value}")
        print(f"   Status: {task.status.value}")
        
        return 0

    def llm_status_command(self, args):
        """Handle the 'llm-status' command."""
        try:
            status = self.llm_launcher.get_processing_status()
            
            print("\nLLM Processing Status:")
            print("=" * 50)
            print(f"Provider: {status.get('provider', 'None')}")
            print(f"Workspace: {status.get('workspace', 'None')}")
            
            if status.get('outputs'):
                print(f"\nGenerated Outputs:")
                for output in status['outputs']:
                    print(f"  - {output}")
            else:
                print(f"\nGenerated Outputs: None")
            
            if status.get('reports'):
                print(f"\nGenerated Reports:")
                for report in status['reports']:
                    print(f"  - {report}")
            else:
                print(f"\nGenerated Reports: None")
            
            return 0
            
        except Exception as e:
            self.logger.log_error(e, "LLM status check")
            return 1

    def jobs_command(self, args):
        """Handle the 'jobs' command."""
        try:
            if args.action == 'search':
                return self._jobs_search_command(args)
            elif args.action == 'list':
                return self._jobs_list_command(args)
            elif args.action == 'show':
                return self._jobs_show_command(args)
            elif args.action == 'import':
                return self._jobs_import_command(args)
            else:
                print(f"Unknown jobs action: {args.action}")
                return 1
        except Exception as e:
            self.logger.log_error(e, f"Jobs command: {args.action}")
            return 1

    def _jobs_search_command(self, args):
        """Handle 'jobs search' subcommand."""
        # Build filters
        filters = {}
        if args.location:
            filters['location'] = args.location
        if args.min_salary:
            filters['min_salary'] = args.min_salary
        if args.tags:
            filters['tags'] = args.tags.split(',')
        if args.company:
            filters['company'] = args.company
        if args.limit:
            filters['limit'] = args.limit
        
        # Add URLs to filters if provided
        if args.urls:
            filters['urls'] = args.urls.split(',')
        
        # Build sources
        sources = args.sources.split(',') if args.sources else None
        
        # Build outputs
        outputs = {
            'capture_md': args.capture_md,
            'capture_pdf': args.capture_pdf
        }
        if args.outdir:
            outputs['outdir'] = args.outdir
        
        # Execute search
        result = self.job_collector.search(
            query=args.query or "",
            filters=filters,
            sources=sources,
            outputs=outputs
        )
        
        # Print results
        print(f"\n[OK] Search completed: {result.search_id}")
        print(f"   Query: {result.query or '(none)'}")
        print(f"   Jobs found: {len(result.jobs)}")
        print(f"   Sources: {', '.join(result.sources)}")
        if result.error_log:
            print(f"   Errors: {len(result.error_log)}")
        
        print(f"\n[FILE] Results saved to: workspace/job_searches/searches/{result.search_id}.md")
        
        if result.jobs:
            print("\nTop 5 results:")
            for i, job in enumerate(result.jobs[:5], 1):
                print(f"  {i}. {job.title} at {job.company} ({job.location})")
                print(f"     {job.url}")
        
        return 0

    def _jobs_list_command(self, args):
        """Handle 'jobs list' subcommand."""
        searches = self.job_store.list_searches(limit=args.limit if args.limit else 20)
        
        if not searches:
            print("\nNo job searches found.")
            return 0
        
        print("\nRecent Job Searches:")
        print("=" * 80)
        print(f"{'ID':<20} {'Query':<30} {'Date':<12} {'Jobs':<6}")
        print("-" * 80)
        
        for search in searches:
            date_str = search.created_at.strftime('%Y-%m-%d')
            query_preview = search.query[:28] + "..." if len(search.query) > 30 else search.query
            print(f"{search.search_id:<20} {query_preview:<30} {date_str:<12} {len(search.jobs):<6}")
        
        return 0

    def _jobs_show_command(self, args):
        """Handle 'jobs show' subcommand."""
        result = self.job_store.load_search_result(args.search_id)
        
        if not result:
            print(f"\n[ERROR] Search not found: {args.search_id}")
            return 1
        
        print(f"\n[INFO] Job Search: {result.search_id}")
        print("=" * 80)
        print(f"Query: {result.query or '(none)'}")
        print(f"Created: {result.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Jobs: {len(result.jobs)}")
        print(f"Sources: {', '.join(result.sources)}")
        
        if result.filters:
            print("\nFilters:")
            for key, value in result.filters.items():
                print(f"  {key}: {value}")
        
        if result.jobs:
            print(f"\nJobs ({len(result.jobs)} total):")
            for i, job in enumerate(result.jobs, 1):
                print(f"\n{i}. {job.title}")
                print(f"   Company: {job.company}")
                print(f"   Location: {job.location}")
                if job.salary:
                    print(f"   Salary: {job.salary}")
                print(f"   URL: {job.url}")
        
        if result.error_log:
            print(f"\nErrors ({len(result.error_log)}):")
            for error in result.error_log:
                print(f"  {error['stage']}: {error.get('url', 'N/A')}")
                print(f"    {error.get('message', 'Unknown error')}")
        
        return 0

    def _jobs_import_command(self, args):
        """Handle 'jobs import' subcommand."""
        result = self.job_store.load_search_result(args.search_id)
        
        if not result:
            print(f"\n[ERROR] Search not found: {args.search_id}")
            return 1
        
        if not result.jobs:
            print("\n[ERROR] No jobs found in search")
            return 1
        
        # Determine which jobs to import
        if args.job_indices:
            # Import specific indices
            indices = [int(i.strip()) for i in args.job_indices.split(',')]
            jobs_to_import = [result.jobs[i-1] for i in indices if 1 <= i <= len(result.jobs)]
        else:
            # Import all jobs
            jobs_to_import = result.jobs
        
        if not jobs_to_import:
            print("\n[ERROR] No valid jobs to import")
            return 1
        
        priority = TaskPriority(args.priority) if args.priority else TaskPriority.MEDIUM
        
        # Import each job as a task
        task_ids = []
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
                    priority=priority,
                    tags=["job-search", job.source] + job.tags,
                    metadata=task_metadata
                )
                task_ids.append(task.task_id)
                print(f"[OK] Created task: {task.task_id} - {job.title}")
            except Exception as e:
                self.logger.logger.error(f"Error importing job: {e}")
                print(f"[ERROR] Failed to import job: {job.title}")
        
        print(f"\n[OK] Imported {len(task_ids)} jobs as tasks")
        return 0

    def _generate_from_task_command(self, args):
        """Generate resume from a backlog task."""
        # Load the task
        task = self.backlog_manager.get_task(args.task_id)
        if not task:
            self.logger.logger.error(f"Task not found: {args.task_id}")
            print(f"[ERROR] Task not found: {args.task_id}")
            return 1
        
        # Extract job information from task metadata
        metadata = task.metadata or {}
        job_profile = metadata.get('job_profile', {})
        
        # Get profile ID (required for generation)
        profile_id = args.profile_id or job_profile.get('profile_id') or metadata.get('profile_id')
        if not profile_id:
            self.logger.logger.error("Profile ID required for resume generation. Use --profile-id or ensure task has profile_id in metadata")
            print("[ERROR] Profile ID required. Use: --profile-id PROFILE_ID")
            return 1
        
        # Get job description from task
        job_description_text = task.description
        if not job_description_text:
            self.logger.logger.error("Task has no job description")
            print("[ERROR] Task has no job description")
            return 1
        
        # Create temporary workspace for generation
        temp_dir = Path("workspace/temp_generation")
        temp_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            # Save job description to temp file
            job_file = temp_dir / f"job_{args.task_id}.md"
            job_file.write_text(job_description_text)
            
            # Load personal CV from profile
            profile_manager = PersonalProfileManager(self.config_manager)
            profile_data = profile_manager.get_profile(profile_id)
            if not profile_data:
                self.logger.logger.error(f"Profile not found: {profile_id}")
                print(f"[ERROR] Profile not found: {profile_id}")
                return 1
            
            # Get CV file path from profile
            cv_path = profile_data.get('source_cv')
            if not cv_path or not Path(cv_path).exists():
                self.logger.logger.error(f"Personal CV not found for profile: {profile_id}")
                print(f"[ERROR] Personal CV not found for profile: {profile_id}")
                return 1
            
            # Create symlink or copy CV to temp dir
            cv_file = temp_dir / f"cv_{profile_id}.md"
            if Path(cv_path).exists():
                if Path(cv_path).suffix == '.md':
                    import shutil
                    shutil.copy2(cv_path, cv_file)
                else:
                    # Need to convert
                    self.logger.logger.error("CV conversion not implemented for non-MD files yet")
                    print("[ERROR] Only .md CV files are supported for now")
                    return 1
            
            # Now we have job_file and cv_file, let's generate
            self.logger.logger.info(f"Starting resume generation for task {args.task_id} with profile {profile_id}")
            
            # Use LLM processing if provider specified
            if args.llm_provider:
                results = self.resume_processor.process_with_llm(
                    job_file, cv_file, args.llm_provider,
                    wait_for_completion=not args.no_wait
                )
                
                if 'error' in results:
                    self.logger.log_error(Exception(results['error']), "LLM processing")
                    print(f"[ERROR] {results['error']}")
                    return 1
                
                if results['status'] == 'completed':
                    print("[OK] Resume generation completed successfully")
                    # Update task status
                    self.backlog_manager.update_task(args.task_id, status=TaskStatus.IN_PROGRESS)
                    return 0
                elif results['status'] == 'launched':
                    print("[OK] LLM processing launched. Check status with: iv-cvgen llm-status")
                    return 0
                else:
                    print(f"[ERROR] LLM processing failed: {results.get('message', 'Unknown error')}")
                    return 1
            else:
                # Traditional processing
                from cli.progress_tracker import ProgressTracker
                total_steps = 5
                progress = ProgressTracker(total_steps)
                
                results = self.resume_processor.process_personalized_resume(job_file, cv_file, progress)
                
                # Log results
                for cv_name, result in results.items():
                    if 'error' in result:
                        self.logger.log_error(Exception(result['error']), f"Processing {cv_name}")
                        print(f"[ERROR] {result['error']}")
                    else:
                        score = result.get('score', 0)
                        status = result.get('status', 'Unknown')
                        print(f"[OK] Generated resume: score={score}, status={status}")
                
                progress.complete()
                print("[OK] Resume generation completed")
                # Update task status
                self.backlog_manager.update_task(args.task_id, status=TaskStatus.IN_PROGRESS)
                return 0
                
        finally:
            # Clean up temp directory
            try:
                import shutil
                shutil.rmtree(temp_dir, ignore_errors=True)
            except:
                pass

    def _find_job_description(self, input_dir: Path) -> Path:
        """Find job description file in input directory."""
        job_patterns = ['*job*', '*jd*', '*description*', '*requirement*']
        
        for pattern in job_patterns:
            for file in input_dir.glob(f"*{pattern}*"):
                if file.suffix.lower() in ['.txt', '.md', '.pdf', '.docx']:
                    return file
        
        # If no specific pattern found, look for any file that might be a job description
        for file in input_dir.iterdir():
            if file.is_file() and file.suffix.lower() in ['.txt', '.md', '.pdf', '.docx']:
                # Check if it's likely a job description (not a CV)
                if not any(cv_indicator in file.name.lower() for cv_indicator in ['cv', 'resume', 'candidate']):
                    return file
        
        return None
    
    def _find_personal_cv(self, input_dir: Path) -> Path:
        """Find personal CV file in input directory."""
        cv_patterns = ['*cv*', '*resume*', '*personal*']
        
        for pattern in cv_patterns:
            for file in input_dir.glob(f"*{pattern}*"):
                if file.suffix.lower() in ['.txt', '.md', '.pdf', '.docx']:
                    return file
        
        # If no specific pattern found, look for any file that might be a personal CV
        for file in input_dir.iterdir():
            if file.is_file() and file.suffix.lower() in ['.txt', '.md', '.pdf', '.docx']:
                # Check if it's likely a personal CV (not a job description)
                if not any(jd_indicator in file.name.lower() for jd_indicator in ['job', 'description', 'requirement', 'jd']):
                    return file
        
        return None

def create_parser():
    """Create the argument parser with all subcommands."""
    parser = argparse.ArgumentParser(
        description='Personalized Resume Generation Tool - Automated resume tailoring and job match analysis',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s generate-resume --input-dir workspace/input --output-dir workspace/output
  %(prog)s convert input.docx output.md
  %(prog)s cleanup
  %(prog)s viewer --port 8080
  %(prog)s validate --config custom-config.yaml
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Generate Resume command
    generate_resume_parser = subparsers.add_parser(
        'generate-resume', 
        help='Generate personalized resume from personal CV and job description'
    )
    generate_resume_parser.add_argument(
        '--input-dir', 
        default='workspace/input',
        help='Input directory containing personal CV and job description (default: workspace/input)'
    )
    generate_resume_parser.add_argument(
        '--output-dir', 
        default='workspace/output',
        help='Output directory for personalized resume (default: workspace/output)'
    )
    generate_resume_parser.add_argument(
        '--cleanup', 
        action='store_true',
        help='Clean workspace before processing'
    )
    generate_resume_parser.add_argument(
        '--validate-only', 
        action='store_true',
        help='Only validate existing outputs without reprocessing'
    )
    generate_resume_parser.add_argument(
        '--llm-provider',
        choices=['cursor', 'claude', 'gemini', 'codex'],
        help='Use LLM provider for resume generation (cursor, claude, gemini, codex)'
    )
    generate_resume_parser.add_argument(
        '--no-wait',
        action='store_true',
        help='Launch LLM and return immediately (don\'t wait for completion)'
    )
    
    # Convert command
    convert_parser = subparsers.add_parser(
        'convert', 
        help='Convert files between formats'
    )
    convert_parser.add_argument(
        'input_file', 
        help='Input file to convert'
    )
    convert_parser.add_argument(
        'output_file', 
        help='Output file path'
    )
    convert_parser.add_argument(
        '--format', 
        choices=['docx', 'pdf', 'txt', 'md'],
        help='Target format (auto-detected from output file extension)'
    )
    
    # Cleanup command
    cleanup_parser = subparsers.add_parser(
        'cleanup', 
        help='Clean workspace directories'
    )
    
    # Viewer command
    viewer_parser = subparsers.add_parser(
        'viewer', 
        help='Start markdown viewer web interface'
    )
    viewer_parser.add_argument(
        '--host', 
        default='localhost',
        help='Host to bind the viewer to (default: localhost)'
    )
    viewer_parser.add_argument(
        '--port', 
        type=int, 
        default=5000,
        help='Port to bind the viewer to (default: 5000)'
    )
    viewer_parser.add_argument(
        '--debug', 
        action='store_true',
        help='Enable debug mode'
    )
    
    # Validate command
    validate_parser = subparsers.add_parser(
        'validate', 
        help='Validate configuration file'
    )
    validate_parser.add_argument(
        '--config', 
        help='Configuration file to validate (default: config.yaml)'
    )
    
    # Profile command
    profile_parser = subparsers.add_parser(
        'profile', 
        help='Manage personal profiles'
    )
    profile_parser.add_argument(
        'action',
        choices=['create', 'list', 'show', 'update', 'delete'],
        help='Profile action to perform'
    )
    profile_parser.add_argument(
        '--cv-file',
        help='CV file path (for create action)'
    )
    profile_parser.add_argument(
        '--name',
        help='Profile name (for create action)'
    )
    profile_parser.add_argument(
        '--profile-id',
        help='Profile ID (for show, update, delete actions)'
    )
    profile_parser.add_argument(
        '--preferences',
        help='Preferences JSON string (for update action)'
    )

    # Backlog command
    backlog_parser = subparsers.add_parser(
        'backlog',
        help='Manage task backlog'
    )
    backlog_parser.add_argument(
        'action',
        choices=['create', 'list', 'show', 'update', 'delete', 'start', 'complete', 'assign', 'depends', 'stats', 'import', 'generate'],
        help='Backlog action to perform'
    )
    backlog_parser.add_argument(
        'title',
        nargs='?',
        help='Task title (for create action)'
    )
    backlog_parser.add_argument(
        '--task-id',
        help='Task ID (for show, update, delete, start, complete, assign, depends actions)'
    )
    backlog_parser.add_argument(
        '--description',
        help='Task description (for create/update actions)'
    )
    backlog_parser.add_argument(
        '--priority',
        choices=['low', 'medium', 'high', 'critical'],
        help='Task priority'
    )
    backlog_parser.add_argument(
        '--status',
        choices=['todo', 'in-progress', 'done', 'blocked'],
        help='Task status (for list/update actions)'
    )
    backlog_parser.add_argument(
        '--assignee',
        help='Task assignee'
    )
    backlog_parser.add_argument(
        '--tags',
        help='Comma-separated tags'
    )
    backlog_parser.add_argument(
        '--due-date',
        help='Due date (ISO format: YYYY-MM-DD)'
    )
    backlog_parser.add_argument(
        '--estimated-hours',
        type=float,
        help='Estimated hours to complete'
    )
    backlog_parser.add_argument(
        '--actual-hours',
        type=float,
        help='Actual hours spent (for complete action)'
    )
    backlog_parser.add_argument(
        '--depends-on',
        help='Dependency task ID (for depends action)'
    )
    backlog_parser.add_argument(
        '--job-description',
        help='Path to job description file (PDF) for auto-configuring create action'
    )
    backlog_parser.add_argument(
        '--company',
        help='Company name associated with job description (create action)'
    )
    backlog_parser.add_argument(
        '--role',
        help='Role or job title associated with job description (create action)'
    )
    backlog_parser.add_argument(
        '--profile-id',
        help='Profile ID to link when creating from job description'
    )
    backlog_parser.add_argument(
        '--score',
        type=float,
        help='Match score to log during complete action'
    )
    backlog_parser.add_argument(
        '--strengths',
        help='Comma-separated strengths/alignments to log during complete action'
    )
    backlog_parser.add_argument(
        '--gaps',
        help='Comma-separated gaps to log during complete action'
    )
    backlog_parser.add_argument(
        '--completion-notes',
        help='Notes to capture while completing a task'
    )
    backlog_parser.add_argument(
        '--url',
        help='URL to import job post from (for import action)'
    )
    backlog_parser.add_argument(
        '--save-as-pdf',
        action='store_true',
        help='Save imported job post as PDF (for import action)'
    )
    backlog_parser.add_argument(
        '--llm-provider',
        choices=['cursor', 'claude-opus', 'claude-sonnet', 'claude-haiku', 'gemini-pro', 'gpt-4', 'gpt-3.5'],
        help='LLM provider for resume generation (for generate action)'
    )
    backlog_parser.add_argument(
        '--no-wait',
        action='store_true',
        help='Do not wait for LLM processing to complete (for generate action)'
    )

    # LLM Status command
    llm_status_parser = subparsers.add_parser(
        'llm-status',
        help='Check LLM processing status'
    )

    # Jobs command
    jobs_parser = subparsers.add_parser(
        'jobs',
        help='Search and manage job postings'
    )
    jobs_parser.add_argument(
        'action',
        choices=['search', 'list', 'show', 'import'],
        help='Job action to perform'
    )
    jobs_parser.add_argument(
        'search_id',
        nargs='?',
        help='Search ID (for show and import actions)'
    )
    jobs_parser.add_argument(
        '--query',
        help='Search query text'
    )
    jobs_parser.add_argument(
        '--location',
        help='Filter by location'
    )
    jobs_parser.add_argument(
        '--min-salary',
        type=int,
        help='Minimum salary threshold'
    )
    jobs_parser.add_argument(
        '--tags',
        help='Comma-separated tags (all must match)'
    )
    jobs_parser.add_argument(
        '--company',
        help='Filter by company name'
    )
    jobs_parser.add_argument(
        '--limit',
        type=int,
        help='Maximum number of results'
    )
    jobs_parser.add_argument(
        '--sources',
        help='Comma-separated sources (remotive_api, rss, manual, adzuna_api)'
    )
    jobs_parser.add_argument(
        '--urls',
        help='Comma-separated URLs for manual source'
    )
    jobs_parser.add_argument(
        '--capture-md',
        action='store_true',
        help='Capture job postings as Markdown'
    )
    jobs_parser.add_argument(
        '--capture-pdf',
        action='store_true',
        help='Capture job postings as PDF'
    )
    jobs_parser.add_argument(
        '--outdir',
        help='Output directory for captures'
    )
    jobs_parser.add_argument(
        '--job-indices',
        help='Comma-separated job indices to import (for import action)'
    )
    jobs_parser.add_argument(
        '--priority',
        choices=['low', 'medium', 'high', 'critical'],
        help='Priority for imported tasks'
    )

    return parser

def main():
    """Main entry point for the CLI."""
    parser = create_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    cli = PersonalizedResumeCLI()
    
    try:
        if args.command == 'generate-resume':
            return cli.generate_resume_command(args)
        elif args.command == 'convert':
            return cli.convert_command(args)
        elif args.command == 'cleanup':
            return cli.cleanup_command(args)
        elif args.command == 'viewer':
            return cli.viewer_command(args)
        elif args.command == 'validate':
            return cli.validate_command(args)
        elif args.command == 'profile':
            return cli.profile_command(args)
        elif args.command == 'backlog':
            return cli.backlog_command(args)
        elif args.command == 'llm-status':
            return cli.llm_status_command(args)
        elif args.command == 'jobs':
            return cli.jobs_command(args)
        else:
            parser.print_help()
            return 1
            
    except KeyboardInterrupt:
        cli.logger.logger.info("Operation interrupted by user")
        return 1
    except Exception as e:
        cli.logger.log_error(e, "CLI execution")
        return 1

if __name__ == '__main__':
    sys.exit(main())
