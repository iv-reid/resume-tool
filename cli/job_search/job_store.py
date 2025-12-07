"""
Git-Based Job Search Storage System
Handles reading, writing, and version control of job search results in markdown files.
"""

from pathlib import Path
from typing import List, Optional, Dict, Any
import subprocess
from datetime import datetime

from .job_model import JobSearchResult, Job
from cli.logger import CVProcessorLogger


class JobSearchStore:
    """
    Git-based storage system for job search results.
    
    Stores search results as markdown files in workspace/job_searches/searches/
    with automatic git version control for search history.
    """

    def __init__(self, workspace_dir: str = "workspace/job_searches"):
        """
        Initialize job search store.
        
        Args:
            workspace_dir: Base directory for job search storage
        """
        self.workspace_dir = Path(workspace_dir)
        self.searches_dir = self.workspace_dir / "searches"
        self.captures_dir = self.workspace_dir / "captures"
        self.index_file = self.workspace_dir / "index.md"
        self.logger = CVProcessorLogger()

        # Ensure directories exist
        self._initialize_directories()

    def _initialize_directories(self):
        """Create necessary directories if they don't exist."""
        self.workspace_dir.mkdir(parents=True, exist_ok=True)
        self.searches_dir.mkdir(parents=True, exist_ok=True)
        self.captures_dir.mkdir(parents=True, exist_ok=True)

        # Create index file if it doesn't exist
        if not self.index_file.exists():
            self._create_index()

    def _create_index(self):
        """Create initial index file."""
        content = f"""# Job Search Index

## Search Summary

This file contains a summary of all job searches.

### Statistics
- Total Searches: 0

### Recent Searches

| ID | Query | Created | Jobs Found |
|----|-------|---------|------------|

---
*Last updated: {datetime.now().isoformat()}*
"""
        self.index_file.write_text(content, encoding='utf-8')

    def _get_search_file_path(self, search_id: str) -> Path:
        """
        Get file path for a search result.
        
        Args:
            search_id: Search ID
            
        Returns:
            Path to search markdown file
        """
        return self.searches_dir / f"{search_id}.md"

    def save_search_result(self, result: JobSearchResult, commit_message: Optional[str] = None) -> Path:
        """
        Save search result to markdown file.
        
        Args:
            result: Search result to save
            commit_message: Optional git commit message
            
        Returns:
            Path to saved file
        """
        try:
            # Write result to file
            file_path = self._get_search_file_path(result.search_id)
            file_path.write_text(result.to_markdown(), encoding='utf-8')

            # Update index
            self._update_index()

            # Commit to git if in a git repository
            if commit_message:
                self._git_commit(file_path, commit_message or f"Save search {result.search_id}")

            self.logger.logger.info(f"Saved search {result.search_id} to {file_path}")
            return file_path

        except Exception as e:
            self.logger.log_error(e, f"Saving search {result.search_id}")
            raise

    def load_search_result(self, search_id: str) -> Optional[JobSearchResult]:
        """
        Load search result from markdown file.
        
        Args:
            search_id: Search ID to load
            
        Returns:
            JobSearchResult instance or None if not found
        """
        try:
            file_path = self._get_search_file_path(search_id)

            if not file_path.exists():
                self.logger.logger.warning(f"Search file not found: {search_id}")
                return None

            content = file_path.read_text()
            result = JobSearchResult.from_markdown(content)

            return result

        except Exception as e:
            self.logger.log_error(e, f"Loading search {search_id}")
            return None

    def list_searches(self, limit: int = 50) -> List[JobSearchResult]:
        """
        List recent search results.
        
        Args:
            limit: Maximum number of searches to return
            
        Returns:
            List of search results (newest first)
        """
        try:
            results = []

            # Load all search files
            for search_file in sorted(self.searches_dir.glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True):
                try:
                    content = search_file.read_text()
                    result = JobSearchResult.from_markdown(content)
                    results.append(result)
                    
                    if len(results) >= limit:
                        break

                except Exception as e:
                    self.logger.logger.warning(f"Error loading search file {search_file}: {e}")
                    continue

            return results

        except Exception as e:
            self.logger.log_error(e, "Listing searches")
            return []

    def _update_index(self):
        """Update the index file with current search summary."""
        try:
            all_searches = self.list_searches(limit=100)
            stats = self._get_statistics(all_searches)

            # Build index content
            content = f"""# Job Search Index

## Search Summary

This file contains a summary of all job searches.

### Statistics
- Total Searches: {stats['total_searches']}
- Total Jobs Found: {stats['total_jobs']}
- Sources Used: {', '.join(stats['sources'])}
- Date Range: {stats['date_range']}

### Recent Searches

| ID | Query | Created | Jobs Found | Sources |
|----|-------|---------|------------|---------|
"""

            for result in all_searches[:20]:  # Show last 20
                sources_str = ', '.join(result.sources[:2])  # First 2 sources
                if len(result.sources) > 2:
                    sources_str += "..."
                content += f"| {result.search_id} | {result.query[:40]} | {result.created_at.strftime('%Y-%m-%d %H:%M')} | {len(result.jobs)} | {sources_str} |\n"

            content += f"\n---\n*Last updated: {datetime.now().isoformat()}*\n"

            self.index_file.write_text(content, encoding='utf-8')

        except Exception as e:
            self.logger.log_error(e, "Updating search index")

    def _get_statistics(self, searches: List[JobSearchResult]) -> Dict[str, Any]:
        """
        Get statistics about searches.
        
        Args:
            searches: List of search results
            
        Returns:
            Dictionary with statistics
        """
        stats = {
            'total_searches': len(searches),
            'total_jobs': sum(len(s.jobs) for s in searches),
            'sources': set(),
            'date_range': 'N/A'
        }

        if searches:
            for search in searches:
                stats['sources'].update(search.sources)
            
            stats['sources'] = sorted(stats['sources'])
            
            # Date range
            created_dates = [s.created_at for s in searches]
            min_date = min(created_dates)
            max_date = max(created_dates)
            stats['date_range'] = f"{min_date.strftime('%Y-%m-%d')} to {max_date.strftime('%Y-%m-%d')}"

        return stats

    def _git_commit(self, file_path: Path, message: str, add: bool = True):
        """
        Commit changes to git repository.
        
        Args:
            file_path: File to commit
            message: Commit message
            add: Whether to add the file (True) or remove it (False)
        """
        try:
            # Find git root starting from the file's parent directory
            current = file_path.parent
            git_root = None
            
            # Traverse up to find .git directory
            for _ in range(20):  # Limit traversal depth
                git_dir = current / '.git'
                if git_dir.exists():
                    git_root = current
                    break
                if current == current.parent:  # Reached filesystem root
                    break
                current = current.parent
            
            if not git_root:
                # Not in a git repository, skip
                return

            # Add the file using relative path from git root
            if add:
                relative_path = file_path.relative_to(git_root)
                subprocess.run(['git', 'add', str(relative_path)], cwd=git_root, check=True)

            # Commit changes
            subprocess.run(
                ['git', 'commit', '-m', message],
                cwd=git_root,
                check=True
            )

        except subprocess.CalledProcessError as e:
            # Git operation failed, log but don't raise
            self.logger.logger.debug(f"Git operation failed: {e}")
        except FileNotFoundError:
            # Git not available, skip git operations
            self.logger.logger.debug("Git not available, skipping version control")

    def save_captured_content(self, url: str, content: str, format: str) -> Path:
        """
        Save captured content (MD/PDF) to captures directory.
        
        Args:
            url: Source URL
            content: Content to save (string for MD, bytes for PDF)
            format: Content format ('md' or 'pdf')
            
        Returns:
            Path to saved file
        """
        try:
            # Create sanitized filename from URL
            import hashlib
            url_hash = hashlib.md5(url.encode()).hexdigest()[:12]
            filename = f"job-{url_hash}.{format}"
            file_path = self.captures_dir / filename
            
            # Save content
            if format == 'md':
                file_path.write_text(content, encoding='utf-8')
            elif format == 'pdf':
                file_path.write_bytes(content)
            else:
                raise ValueError(f"Unsupported format: {format}")
            
            self.logger.logger.info(f"Saved captured content to {file_path}")
            return file_path
            
        except Exception as e:
            self.logger.log_error(e, f"Saving captured content for {url}")
            raise

    def delete_search_result(self, search_id: str, commit_message: Optional[str] = None) -> bool:
        """
        Delete search result file.
        
        Args:
            search_id: Search ID to delete
            commit_message: Optional git commit message
            
        Returns:
            True if delete successful, False otherwise
        """
        try:
            file_path = self._get_search_file_path(search_id)

            if not file_path.exists():
                self.logger.logger.warning(f"Search file not found: {search_id}")
                return False

            # Remove file
            file_path.unlink()

            # Update index
            self._update_index()

            # Commit to git if in a git repository
            if commit_message:
                self._git_commit(file_path, commit_message or f"Delete search {search_id}", add=False)

            self.logger.logger.info(f"Deleted search {search_id}")
            return True

        except Exception as e:
            self.logger.log_error(e, f"Deleting search {search_id}")
            return False

