"""
Clean up job task descriptions by removing navigation junk and linking to captured files.
"""
import sys
import re
from pathlib import Path

sys.path.insert(0, 'C:/code/gen-cv-main')
from cli.backlog_manager import BacklogManager
from cli.job_search import JobSearchStore

def clean_description(description: str, job_url: str, capture_file: str = None) -> str:
    """
    Clean up job description by removing navigation junk.

    Args:
        description: Original description with junk
        job_url: URL to the job posting
        capture_file: Path to captured markdown file

    Returns:
        Cleaned description
    """
    # Create a clean description
    clean_desc = f"""Job posting from: {job_url}

Full job description available in captured file: {capture_file if capture_file else 'Not captured'}

To view the complete job description, see the captured markdown file in:
workspace/job_searches/captures/
"""

    return clean_desc

def main():
    """Clean up all job task descriptions."""
    manager = BacklogManager()

    # Get all job search tasks
    tasks = manager.list_tasks()
    job_tasks = [t for t in tasks if 'job-search' in t.tags]

    print(f'Found {len(job_tasks)} job search tasks to clean')

    cleaned_count = 0
    for task in job_tasks:
        # Check if has junk
        has_junk = 'Find remote jobs' in task.description or 'Boost Your Career' in task.description

        if not has_junk:
            print(f'  [OK] {task.title} - already clean')
            continue

        # Get job URL from metadata
        job_url = task.metadata.get('job_url', '') if task.metadata else ''

        if not job_url:
            print(f'  [WARN] {task.title} - no job URL in metadata, skipping')
            continue

        # Clean the description
        new_description = clean_description(task.description, job_url)

        # Update the task
        try:
            manager.update_task(
                task.task_id,
                description=new_description
            )
            cleaned_count += 1
            print(f'  [OK] Cleaned: {task.title}')
        except Exception as e:
            print(f'  [ERROR] Error cleaning {task.title}: {e}')

    print(f'\n[SUCCESS] Cleaned {cleaned_count} job task descriptions')

if __name__ == '__main__':
    main()
