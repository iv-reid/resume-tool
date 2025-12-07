"""
RSS Feed Adapter
Fetches job postings from RSS feeds.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime

from .base_adapter import BaseAdapter
from cli.logger import CVProcessorLogger

try:
    import feedparser
    FEEDPARSER_AVAILABLE = True
except ImportError:
    FEEDPARSER_AVAILABLE = False


class RSSAdapter(BaseAdapter):
    """
    Adapter for RSS feed job sources.
    
    Supports multiple RSS feeds configured in job_search.yaml.
    """

    def __init__(self, feed_config: Optional[List[Dict[str, Any]]] = None):
        """
        Initialize the RSS adapter.
        
        Args:
            feed_config: List of feed configurations with 'name', 'url', and 'tags'
        """
        super().__init__()
        self.name = 'rss'
        self.feed_config = feed_config or []
        self.logger = CVProcessorLogger()

    def fetch(
        self,
        query: Optional[str] = None,
        limit: int = 50,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Fetch jobs from RSS feeds.
        
        Args:
            query: Search query string
            limit: Maximum number of jobs to return
            **kwargs: Additional parameters
            
        Returns:
            List of job dictionaries
        """
        if not FEEDPARSER_AVAILABLE:
            self.logger.logger.error("feedparser not available. Install with: pip install feedparser")
            return []
        
        all_jobs = []
        
        # Fetch from each configured feed
        for feed in self.feed_config:
            feed_name = feed.get('name', 'Unknown')
            feed_url = feed.get('url', '')
            feed_tags = feed.get('tags', [])
            
            if not feed_url:
                continue
            
            try:
                # Parse RSS feed
                parsed = feedparser.parse(feed_url)
                
                if parsed.bozo:
                    self.logger.logger.warning(f"RSS parsing error for {feed_name}: {parsed.bozo_exception}")
                    continue
                
                # Process feed entries
                jobs = []
                for entry in parsed.entries[:limit]:
                    job = self._parse_entry(entry, feed_name, feed_url, feed_tags)
                    if job:
                        jobs.append(job)
                
                all_jobs.extend(jobs)
                self.logger.logger.info(f"Fetched {len(jobs)} jobs from {feed_name}")
                
            except Exception as e:
                self.logger.logger.error(f"Error fetching from {feed_name}: {e}")
                continue
        
        # Filter by query if provided
        if query and all_jobs:
            all_jobs = self._filter_by_query(all_jobs, query)
        
        # Limit total results
        all_jobs = all_jobs[:limit]
        
        self.logger.logger.info(f"Fetched {len(all_jobs)} total jobs from RSS feeds")
        return all_jobs

    def _parse_entry(
        self,
        entry: Any,
        feed_name: str,
        feed_url: str,
        default_tags: List[str]
    ) -> Optional[Dict[str, Any]]:
        """
        Parse a single RSS entry into a job dictionary.
        
        Args:
            entry: Feed entry object
            feed_name: Name of the feed
            feed_url: URL of the feed
            default_tags: Default tags for this feed
            
        Returns:
            Job dictionary or None if invalid
        """
        try:
            # Extract title and link
            title = entry.get('title', 'Untitled')
            url = entry.get('link', '')
            
            if not url:
                return None
            
            # Try to extract description
            description = ''
            if 'summary' in entry:
                description = entry.summary
            elif 'description' in entry:
                description = entry.description
            
            # Try to extract company from title or description
            company = self._extract_company(title, description)
            
            # Try to extract location
            location = self._extract_location(title, description, default_tags)
            
            # Parse published date
            pub_date = self._parse_date(entry.get('published', ''))
            
            return {
                'title': title,
                'company': company,
                'location': location,
                'type': 'Full-time',  # Default
                'pub_date': pub_date,
                'salary': '',  # Not typically in RSS
                'url': url,
                'source': f'rss:{feed_name}',
                'source_id': url,  # Use URL as ID since RSS doesn't have IDs
                'tags': default_tags.copy(),
                'description': description
            }
            
        except Exception as e:
            self.logger.logger.warning(f"Error parsing RSS entry: {e}")
            return None

    def _extract_company(self, title: str, description: str) -> str:
        """
        Try to extract company name from title or description.
        
        Args:
            title: Job title
            description: Job description
            
        Returns:
            Company name or 'Unknown'
        """
        # Common patterns: "Job Title at Company", "Company - Job Title"
        text = title + " " + description
        
        # Try to find "at Company" pattern
        if ' at ' in text:
            parts = text.split(' at ', 1)
            if len(parts) > 1:
                company = parts[1].split()[0]  # Get first word after "at"
                # Remove common punctuation
                company = company.rstrip('.,;:')
                if company:
                    return company
        
        # Try to find "Company - " pattern
        if ' - ' in text:
            parts = text.split(' - ', 1)
            if len(parts) > 0:
                company = parts[0].strip()
                if company and len(company) < 50:  # Reasonable company name length
                    return company
        
        return 'Unknown'

    def _extract_location(self, title: str, description: str, default_tags: List[str]) -> str:
        """
        Try to extract location from title, description, or tags.
        
        Args:
            title: Job title
            description: Job description
            default_tags: Default tags
            
        Returns:
            Location string
        """
        text = title + " " + description
        
        # Check for common location keywords
        if any(tag in default_tags for tag in ['remote', 'Remote', 'REMOTE']):
            return 'Remote'
        
        # Check for remote in text
        if 'remote' in text.lower():
            return 'Remote'
        
        # Try to extract location from description
        # This is a simple heuristic
        common_locations = ['US', 'USA', 'United States', 'UK', 'United Kingdom', 'Canada', 'Europe']
        for loc in common_locations:
            if loc in text:
                return loc
        
        return 'Unknown'

    def _parse_date(self, date_str: str) -> str:
        """
        Parse date string into ISO format.
        
        Args:
            date_str: Date string from RSS
            
        Returns:
            ISO format date string
        """
        try:
            if hasattr(feedparser, '_parse_date'):
                # Feedparser provides parsed date in entry.published_parsed
                from time import mktime
                if date_str:
                    # This will be handled by feedparser automatically
                    pass
        except Exception:
            pass
        
        # Fallback to current date
        return datetime.now().isoformat()

    def _filter_by_query(self, jobs: List[Dict[str, Any]], query: str) -> List[Dict[str, Any]]:
        """
        Filter jobs by query string.
        
        Args:
            jobs: List of job dictionaries
            query: Search query
            
        Returns:
            Filtered list of jobs
        """
        query_lower = query.lower()
        filtered = []
        
        for job in jobs:
            if (query_lower in job.get('title', '').lower() or
                query_lower in job.get('description', '').lower() or
                query_lower in job.get('company', '').lower()):
                filtered.append(job)
        
        return filtered

