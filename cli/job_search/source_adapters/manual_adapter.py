"""
Manual Adapter
Handles manually provided job URLs.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
import re

from .base_adapter import BaseAdapter
from cli.logger import CVProcessorLogger


class ManualAdapter(BaseAdapter):
    """
    Adapter for manually provided job URLs.
    
    Creates job entries from URLs without fetching content.
    Useful for importing individual job postings.
    """

    def __init__(self):
        """Initialize the manual adapter."""
        super().__init__()
        self.name = 'manual'
        self.logger = CVProcessorLogger()

    def fetch(
        self,
        query: Optional[str] = None,
        limit: int = 50,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Fetch jobs from manually provided URLs.
        
        Args:
            query: Not used for manual adapter
            limit: Maximum number of jobs to return
            **kwargs: Must include 'urls' parameter (list of URL strings)
            
        Returns:
            List of job dictionaries
        """
        urls = kwargs.get('urls', [])
        
        if not urls:
            self.logger.logger.warning("No URLs provided to manual adapter")
            return []
        
        # Convert single URL to list
        if isinstance(urls, str):
            urls = [urls]
        
        jobs = []
        for url in urls[:limit]:
            job = self._url_to_job(url)
            if job:
                jobs.append(job)
        
        self.logger.logger.info(f"Created {len(jobs)} jobs from manual URLs")
        return jobs

    def _url_to_job(self, url: str) -> Optional[Dict[str, Any]]:
        """
        Convert a URL into a job dictionary.
        
        Args:
            url: Job posting URL
            
        Returns:
            Job dictionary or None if invalid
        """
        try:
            if not url or not url.startswith('http'):
                return None
            
            # Try to infer job details from URL
            title = self._infer_title_from_url(url)
            company = self._infer_company_from_url(url)
            location = 'Unknown'
            job_type = 'Full-time'
            
            # Detect if LinkedIn
            if 'linkedin.com' in url.lower():
                self.logger.logger.info("LinkedIn URL detected in manual adapter (will be handled by capture phase)")
                # LinkedIn URLs are allowed in manual mode for individual capture
            
            return {
                'title': title,
                'company': company,
                'location': location,
                'type': job_type,
                'pub_date': datetime.now().isoformat(),
                'salary': '',
                'url': url,
                'source': 'manual',
                'source_id': url,  # Use URL as ID
                'tags': [],
                'description': ''  # Will be filled by capture phase if enabled
            }
            
        except Exception as e:
            self.logger.logger.warning(f"Error converting URL to job: {e}")
            return None

    def _infer_title_from_url(self, url: str) -> str:
        """
        Try to infer job title from URL patterns.
        
        Args:
            url: Job URL
            
        Returns:
            Inferred job title
        """
        # Common URL patterns
        # /jobs/senior-software-engineer-12345
        # /job/senior-software-engineer
        # /position/python-developer
        
        # Extract path segments
        path_match = re.search(r'/(jobs?|positions?|careers?)[/-]([^/?]+)', url.lower())
        if path_match:
            title_slug = path_match.group(2)
            # Convert slug to readable title
            title = title_slug.replace('-', ' ').title()
            return title
        
        # Fallback
        return 'Job from Manual Import'

    def _infer_company_from_url(self, url: str) -> str:
        """
        Try to infer company name from URL domain.
        
        Args:
            url: Job URL
            
        Returns:
            Inferred company name
        """
        # Extract domain
        domain_match = re.search(r'https?://([^/]+)', url)
        if domain_match:
            domain = domain_match.group(1)
            # Remove www. and common TLDs
            domain = domain.replace('www.', '')
            domain = domain.split('.')[0]
            
            # Capitalize
            if domain:
                return domain[0].upper() + domain[1:].lower()
        
        return 'Unknown'

