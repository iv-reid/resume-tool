"""
Embed actual job description content into task descriptions.
"""
import sys
import re
from pathlib import Path

sys.path.insert(0, 'C:/code/gen-cv-main')
from cli.backlog_manager import BacklogManager
from cli.job_search import JobSearchStore

def clean_markdown_content(content: str) -> str:
    """
    Clean markdown content by removing navigation junk but keeping job details.

    Args:
        content: Raw markdown content

    Returns:
        Cleaned content with only job description
    """
    lines = content.split('\n')

    # Find where actual job content starts (after the navigation junk)
    start_idx = 0
    for i, line in enumerate(lines):
        # Look for the job title header
        if line.startswith('# [Hiring]') or line.startswith('# '):
            start_idx = i
            break

    # Find where to end (before footer junk)
    end_idx = len(lines)
    for i in range(len(lines) - 1, start_idx, -1):
        # Stop before "Apply for this position" or similar footer content
        if 'Apply for this position' in lines[i] or 'Unlock' in lines[i]:
            end_idx = i
            break
        # Also stop at repetitive navigation
        if i > start_idx + 50 and lines[i].startswith('Back to'):
            end_idx = i
            break

    # Extract the relevant content
    cleaned_lines = lines[start_idx:end_idx]

    # Remove duplicate navigation sections in the middle
    filtered_lines = []
    skip_until = -1

    for i, line in enumerate(cleaned_lines):
        if i < skip_until:
            continue

        # Skip navigation blocks
        if 'Find remote jobs' in line or 'Search by skill' in line:
            # Skip next 10 lines (typical nav block size)
            skip_until = i + 10
            continue

        if 'Boost Your Career' in line:
            skip_until = i + 5
            continue

        if 'Kickstart Your Job Search' in line:
            skip_until = i + 10
            continue

        filtered_lines.append(line)

    return '\n'.join(filtered_lines).strip()

def find_captured_content(job_url: str, company: str, role: str) -> str:
    """
    Find the captured content for a job from the captured markdown files.

    Args:
        job_url: URL of the job posting
        company: Company name
        role: Job role/title

    Returns:
        Captured markdown content or None
    """
    captures_dir = Path('workspace/job_searches/captures')

    # Search through all captured markdown files
    for md_file in captures_dir.glob('job-*.md'):
        try:
            content = md_file.read_text(encoding='utf-8', errors='ignore')

            # Check if this file contains the job by matching company and role
            # or by matching the URL
            if (job_url and job_url in content) or \
               (company and role and company in content and role in content):
                return content
        except Exception as e:
            continue

    return None

def main():
    """Embed job descriptions into task descriptions."""
    manager = BacklogManager()

    # Get all job search tasks
    tasks = manager.list_tasks()
    job_tasks = [t for t in tasks if 'job-search' in t.tags]

    print(f'Found {len(job_tasks)} job search tasks to update')

    updated_count = 0
    for task in job_tasks:
        # Skip if already has embedded content (description is long)
        if len(task.description) > 1000:
            print(f'  [SKIP] {task.title} - already has embedded content')
            continue

        # Get job metadata
        if not task.metadata:
            print(f'  [SKIP] {task.title} - no metadata')
            continue

        job_url = task.metadata.get('job_url', '')
        search_id = task.metadata.get('job_search_id', '')
        company = task.metadata.get('job_profile', {}).get('company', '')
        role = task.metadata.get('job_profile', {}).get('role', '')
        location = task.metadata.get('job_location', '')
        salary = task.metadata.get('job_salary', '')

        if not job_url:
            print(f'  [SKIP] {task.title} - no job URL')
            continue

        # Find captured content
        raw_content = find_captured_content(job_url, company, role)

        if not raw_content:
            print(f'  [WARN] {task.title} - captured content not found')
            continue

        # Clean the captured content
        try:
            cleaned_content = clean_markdown_content(raw_content)

            # Create new description with metadata and full content
            new_description = f"""**Company:** {company}
**Role:** {role}
**Location:** {location}
**Salary:** {salary if salary else 'Not specified'}
**Apply at:** {job_url}

---

{cleaned_content}
"""

            # Update the task
            manager.update_task(
                task.task_id,
                description=new_description
            )
            updated_count += 1
            print(f'  [OK] Updated: {task.title} ({len(cleaned_content)} chars)')

        except Exception as e:
            print(f'  [ERROR] Error updating {task.title}: {e}')

    print(f'\n[SUCCESS] Updated {updated_count} job task descriptions with full content')

if __name__ == '__main__':
    main()
