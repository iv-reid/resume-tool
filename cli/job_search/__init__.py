"""
Job Search Module
Comprehensive job search collector for integrating with resume generation workflow.
"""

from .job_model import Job, JobSearchResult
from .job_store import JobSearchStore
from .job_collector import JobCollector, generate_search_id
from .filters import JobFilter
from .capture import CaptureEngine
from .job_config import JobSearchConfig

__all__ = [
    'Job',
    'JobSearchResult',
    'JobSearchStore',
    'JobCollector',
    'JobFilter',
    'CaptureEngine',
    'JobSearchConfig',
    'generate_search_id',
]

