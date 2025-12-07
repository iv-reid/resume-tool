"""
LinkedIn Adapter - Compliance Enforcement
Refuses all LinkedIn scraping requests per ToS.
"""

from typing import List, Dict, Any, Optional

from .base_adapter import BaseAdapter


class LinkedInAdapter(BaseAdapter):
    """
    Refuses all LinkedIn scraping requests with compliant alternatives.
    
    Per LinkedIn's Terms of Service, scraping, crawling, or automated
    collection of job postings is prohibited.
    """

    def __init__(self):
        """Initialize the LinkedIn adapter."""
        super().__init__()
        self.name = 'linkedin'

    def fetch(
        self,
        query: Optional[str] = None,
        limit: int = 50,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Refuse LinkedIn scraping request.
        
        Raises:
            ValueError: Always raises with compliant alternatives message
        """
        raise ValueError(
            "❌ LinkedIn scraping is prohibited per LinkedIn's Terms of Service.\n\n"
            "Compliant alternatives:\n"
            "1. Email alerts: Set up job alerts in LinkedIn, manually copy URLs from emails\n"
            "2. Manual URLs: Use 'manual' source with individual LinkedIn job URLs\n"
            "3. Single-URL capture: Allowed with --capture-md flag for manual LinkedIn URLs"
        )

