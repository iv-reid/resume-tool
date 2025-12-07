"""
Job Filtering Logic
Applies filters to job results based on query, location, salary, tags, company, and limit.
"""

from typing import List, Dict, Any, Optional
import re

from .job_model import Job
from cli.logger import CVProcessorLogger


class JobFilter:
    """
    Job filtering engine.
    
    Applies various filters to job lists: query text matching, location,
    salary parsing/filtering, tag matching, company name matching, and limits.
    """

    def __init__(self):
        """Initialize the filter."""
        self.logger = CVProcessorLogger()

    def filter_jobs(
        self,
        jobs: List[Job],
        query: Optional[str] = None,
        location: Optional[str] = None,
        min_salary: Optional[int] = None,
        tags: Optional[List[str]] = None,
        company: Optional[str] = None,
        limit: Optional[int] = None
    ) -> List[Job]:
        """
        Filter jobs based on provided criteria.
        
        Args:
            jobs: List of Job objects to filter
            query: Text to search in title/description
            location: Location filter (matches text or "remote"/"worldwide")
            min_salary: Minimum salary threshold
            tags: List of tags that must all match
            company: Company name filter
            limit: Maximum number of results to return
            
        Returns:
            Filtered list of Job objects
        """
        filtered = jobs.copy()
        
        # Apply query filter
        if query:
            filtered = self._filter_by_query(filtered, query)
        
        # Apply location filter
        if location:
            filtered = self._filter_by_location(filtered, location)
        
        # Apply salary filter
        if min_salary is not None:
            filtered = self._filter_by_salary(filtered, min_salary)
        
        # Apply tag filter
        if tags:
            filtered = self._filter_by_tags(filtered, tags)
        
        # Apply company filter
        if company:
            filtered = self._filter_by_company(filtered, company)
        
        # Apply limit
        if limit is not None and limit > 0:
            filtered = filtered[:limit]
        
        self.logger.logger.info(f"Filtered {len(jobs)} jobs down to {len(filtered)}")
        return filtered

    def _filter_by_query(self, jobs: List[Job], query: str) -> List[Job]:
        """
        Filter jobs by query text (fuzzy search in title/description).
        
        Args:
            jobs: List of jobs
            query: Search query string
            
        Returns:
            Filtered list
        """
        query_lower = query.lower()
        filtered = []
        
        for job in jobs:
            if (query_lower in job.title.lower() or
                query_lower in job.description.lower() or
                query_lower in job.company.lower()):
                filtered.append(job)
        
        return filtered

    def _filter_by_location(self, jobs: List[Job], location: str) -> List[Job]:
        """
        Filter jobs by location.
        
        Args:
            jobs: List of jobs
            location: Location filter (matches text or "remote"/"worldwide")
            
        Returns:
            Filtered list
        """
        location_lower = location.lower()
        filtered = []
        
        for job in jobs:
            job_location = job.location.lower()
            
            # Special handling for remote/worldwide
            if location_lower in ['remote', 'worldwide', 'anywhere']:
                if ('remote' in job_location or
                    'worldwide' in job_location or
                    'anywhere' in job_location):
                    filtered.append(job)
                    continue
            
            # Regular text matching
            if location_lower in job_location:
                filtered.append(job)
        
        return filtered

    def _filter_by_salary(self, jobs: List[Job], min_salary: int) -> List[Job]:
        """
        Filter jobs by minimum salary.
        
        Args:
            jobs: List of jobs
            min_salary: Minimum salary threshold
            
        Returns:
            Filtered list
        """
        filtered = []
        
        for job in jobs:
            salary = self._parse_salary(job.salary)
            
            # If no salary info, include the job (don't filter out)
            if salary is None:
                filtered.append(job)
                continue
            
            # Check if meets minimum
            if salary >= min_salary:
                filtered.append(job)
        
        return filtered

    def _parse_salary(self, salary_text: str) -> Optional[int]:
        """
        Parse salary from free text (best-effort).
        
        Args:
            salary_text: Salary text (e.g., "$100k - $150k", "120000-150000")
            
        Returns:
            Parsed minimum salary or None if cannot parse
        """
        if not salary_text:
            return None
        
        try:
            # Remove common non-numeric characters except dashes and dots
            cleaned = re.sub(r'[^0-9\-.,]', '', salary_text)
            
            # Try to extract numbers
            numbers = re.findall(r'[\d.,]+', cleaned)
            
            if not numbers:
                return None
            
            # Parse first number as minimum
            min_str = numbers[0].replace(',', '')
            
            # Handle 'k' suffix (thousands)
            if 'k' in salary_text.lower():
                try:
                    return int(float(min_str) * 1000)
                except ValueError:
                    pass
            
            # Regular number
            return int(float(min_str))
            
        except (ValueError, AttributeError):
            return None

    def _filter_by_tags(self, jobs: List[Job], tags: List[str]) -> List[Job]:
        """
        Filter jobs by tags (all must match).
        
        Args:
            jobs: List of jobs
            tags: List of tags that must all be present
            
        Returns:
            Filtered list
        """
        filtered = []
        
        for job in jobs:
            # Check if job has all required tags
            if all(tag in job.tags for tag in tags):
                filtered.append(job)
        
        return filtered

    def _filter_by_company(self, jobs: List[Job], company: str) -> List[Job]:
        """
        Filter jobs by company name.
        
        Args:
            jobs: List of jobs
            company: Company name to match
            
        Returns:
            Filtered list
        """
        company_lower = company.lower()
        filtered = []
        
        for job in jobs:
            if company_lower in job.company.lower():
                filtered.append(job)
        
        return filtered

