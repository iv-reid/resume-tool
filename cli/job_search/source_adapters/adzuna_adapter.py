"""
Adzuna API Adapter
Fetches jobs from Adzuna's job search API.
"""

from typing import List, Dict, Any, Optional
import requests
from datetime import datetime

from .base_adapter import BaseAdapter
from cli.logger import CVProcessorLogger


class AdzunaAdapter(BaseAdapter):
    """
    Adapter for Adzuna job search API.
    
    Requires API credentials (app_id and api_key) configured in job_search.yaml.
    """

    def __init__(self, app_id: Optional[str] = None, api_key: Optional[str] = None):
        """
        Initialize the Adzuna adapter.
        
        Args:
            app_id: Adzuna application ID
            api_key: Adzuna API key
        """
        super().__init__()
        self.name = 'adzuna'
        self.app_id = app_id
        self.api_key = api_key
        self.base_url = "https://api.adzuna.com/v1/api"
        self.logger = CVProcessorLogger()

    def fetch(
        self,
        query: Optional[str] = None,
        limit: int = 50,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Fetch jobs from Adzuna API.
        
        Args:
            query: Search query string
            limit: Maximum number of jobs to return
            **kwargs: Additional parameters (location, salary_min, country, etc.)
            
        Returns:
            List of job dictionaries
        """
        if not self.app_id or not self.api_key:
            self.logger.logger.error("Adzuna API credentials not configured")
            return []
        
        try:
            # Determine country (default to US)
            country = kwargs.get('country', 'us').lower()
            
            # Build API URL
            url = f"{self.base_url}/jobs/{country}/search/{limit}"
            
            # Build parameters
            params = {
                'app_id': self.app_id,
                'app_key': self.api_key
            }
            
            if query:
                params['what'] = query
            
            if 'location' in kwargs:
                params['where'] = kwargs['location']
            
            if 'salary_min' in kwargs:
                params['salary_min'] = kwargs['salary_min']
            
            if 'category' in kwargs:
                params['category'] = kwargs['category']
            
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # Parse jobs from response
            jobs = []
            for result in data.get('results', [])[:limit]:
                normalized_job = self._normalize_job(result)
                if normalized_job:
                    jobs.append(normalized_job)
            
            self.logger.logger.info(f"Fetched {len(jobs)} jobs from Adzuna")
            return jobs
            
        except requests.RequestException as e:
            self.logger.logger.error(f"Error fetching from Adzuna: {e}")
            return []
        except Exception as e:
            self.logger.logger.error(f"Unexpected error in Adzuna adapter: {e}")
            return []

    def _normalize_job(self, raw_job: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Normalize Adzuna job data to standard format.
        
        Args:
            raw_job: Raw job data from Adzuna
            
        Returns:
            Normalized job dictionary or None if invalid
        """
        try:
            return {
                'title': raw_job.get('title', ''),
                'company': raw_job.get('company', {}).get('display_name', 'Unknown'),
                'location': raw_job.get('location', {}).get('display_name', 'Unknown'),
                'type': raw_job.get('contract_type', 'Full-time'),
                'pub_date': raw_job.get('created', datetime.now().isoformat()),
                'salary': self._format_salary(raw_job.get('salary_min'), raw_job.get('salary_max')),
                'url': raw_job.get('redirect_url', ''),
                'source': 'adzuna_api',
                'source_id': str(raw_job.get('id', '')),
                'tags': raw_job.get('category', {}).get('tag', []),
                'description': raw_job.get('description', '')
            }
        except Exception as e:
            self.logger.logger.warning(f"Error normalizing Adzuna job: {e}")
            return None

    def _format_salary(self, min_salary: Optional[Any], max_salary: Optional[Any]) -> str:
        """
        Format salary range into readable string.
        
        Args:
            min_salary: Minimum salary
            max_salary: Maximum salary
            
        Returns:
            Formatted salary string
        """
        try:
            if min_salary and max_salary:
                return f"${min_salary:,} - ${max_salary:,}"
            elif min_salary:
                return f"${min_salary:,}+"
            elif max_salary:
                return f"Up to ${max_salary:,}"
            else:
                return ""
        except (ValueError, TypeError):
            return ""

