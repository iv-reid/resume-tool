"""
Base Adapter for Job Source Integration
Abstract base class for all job source adapters.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional


class BaseAdapter(ABC):
    """
    Abstract base class for job source adapters.
    
    All source adapters must implement the fetch() method to retrieve jobs.
    """

    def __init__(self):
        """Initialize the adapter."""
        self.name = self.__class__.__name__.replace('Adapter', '').lower()

    @abstractmethod
    def fetch(
        self,
        query: Optional[str] = None,
        limit: int = 50,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Fetch jobs from the source.
        
        Args:
            query: Search query string
            limit: Maximum number of jobs to return
            **kwargs: Additional source-specific parameters
            
        Returns:
            List of job dictionaries with standardized fields:
            {
                'title': str,
                'company': str,
                'location': str,
                'type': str,
                'pub_date': str,
                'salary': str,
                'url': str,
                'source': str,
                'source_id': str,
                'tags': List[str],
                'description': str
            }
        """
        pass

    def _normalize_job(self, raw_job: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize a raw job object to standard format.
        
        Args:
            raw_job: Raw job data from source
            
        Returns:
            Normalized job dictionary
        """
        # Default implementation - subclasses should override
        return raw_job

    def __repr__(self) -> str:
        """String representation."""
        return f"<{self.__class__.__name__}(name='{self.name}')>"

