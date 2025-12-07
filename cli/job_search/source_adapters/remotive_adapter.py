"""
Remotive API Adapter
Fetches remote job postings from Remotive API.
"""

from typing import List, Dict, Any, Optional
import requests
from datetime import datetime

from .base_adapter import BaseAdapter
from cli.logger import CVProcessorLogger


class RemotiveAdapter(BaseAdapter):
    """
    Adapter for Remotive remote jobs API.
    
    Note: Remotive doesn't have a public API endpoint, so this adapter
    implements a scrape-based approach. For production, consider using
    official RSS feeds instead.
    """

    def __init__(self):
        """Initialize the Remotive adapter."""
        super().__init__()
        self.name = 'remotive'
        self.base_url = "https://remotive.com/api/remote-jobs"
        self.logger = CVProcessorLogger()

    def fetch(
        self,
        query: Optional[str] = None,
        limit: int = 50,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Fetch jobs from Remotive.
        
        Args:
            query: Search query string
            limit: Maximum number of jobs to return
            **kwargs: Additional parameters (category, search)
            
        Returns:
            List of job dictionaries
        """
        try:
            # Remotive API endpoint structure
            params = {}
            if query:
                params['search'] = query
            if 'category' in kwargs:
                params['category'] = kwargs['category']
            
            params['limit'] = limit
            
            response = requests.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # Parse jobs from response
            jobs = []
            for job_data in data.get('jobs', [])[:limit]:
                normalized_job = self._normalize_job(job_data)
                if normalized_job:
                    jobs.append(normalized_job)
            
            self.logger.logger.info(f"Fetched {len(jobs)} jobs from Remotive")
            return jobs
            
        except requests.RequestException as e:
            self.logger.logger.error(f"Error fetching from Remotive: {e}")
            return []
        except Exception as e:
            self.logger.logger.error(f"Unexpected error in Remotive adapter: {e}")
            return []

    def _normalize_job(self, raw_job: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Normalize Remotive job data to standard format.
        
        Args:
            raw_job: Raw job data from Remotive
            
        Returns:
            Normalized job dictionary or None if invalid
        """
        try:
            return {
                'title': raw_job.get('title', ''),
                'company': raw_job.get('company_name', ''),
                'location': raw_job.get('candidate_required_location', 'Remote'),
                'type': raw_job.get('job_type', 'Full-time'),
                'pub_date': raw_job.get('publication_date', datetime.now().isoformat()),
                'salary': raw_job.get('salary', ''),
                'url': raw_job.get('url', ''),
                'source': 'remotive_api',
                'source_id': str(raw_job.get('id', '')),
                'tags': raw_job.get('tags', []),
                'description': raw_job.get('description', '')
            }
        except Exception as e:
            self.logger.logger.warning(f"Error normalizing Remotive job: {e}")
            return None

