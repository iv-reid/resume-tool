"""
Generate resumes for all 20 technical product manager jobs.
"""
import sys
import subprocess
from pathlib import Path

sys.path.insert(0, 'C:/code/gen-cv-main')
from cli.backlog_manager import BacklogManager

PROFILE_ID = "e4dede1a74245e720cf4bce1e6225b7f"

def main():
    """Generate resumes for all job tasks."""
    manager = BacklogManager()
    job_tasks = [t for t in manager.list_tasks() if 'job-search' in t.tags and t.status.value == 'todo']

    # Filter for the 20 high priority job search tasks
    new_job_tasks = [t for t in job_tasks if t.priority.value == 'high' and 'remotive_api' in t.tags][:20]

    print(f'Generating resumes for {len(new_job_tasks)} jobs...\n')

    generated = 0
    failed = 0

    for i, task in enumerate(new_job_tasks, 1):
        print(f'[{i}/20] {task.title}')

        try:
            # Generate resume using the backlog command
            result = subprocess.run(
                [
                    'iv-cvgen', 'backlog', 'generate',
                    '--task-id', task.task_id,
                    '--profile-id', PROFILE_ID,
                    '--llm-provider', 'claude-sonnet'
                ],
                capture_output=True,
                text=True,
                timeout=180
            )

            if result.returncode == 0:
                print(f'  [OK] Resume generated')
                generated += 1
            else:
                print(f'  [ERROR] Failed: {result.stderr[:200]}')
                failed += 1

        except subprocess.TimeoutExpired:
            print(f'  [ERROR] Timeout after 180s')
            failed += 1
        except Exception as e:
            print(f'  [ERROR] {str(e)[:200]}')
            failed += 1

    print(f'\n[SUMMARY]')
    print(f'  Generated: {generated}')
    print(f'  Failed: {failed}')
    print(f'  Total: {len(new_job_tasks)}')

if __name__ == '__main__':
    main()
