"""
Source Adapters for Job Search
Various adapters to fetch jobs from different sources.
"""

from .base_adapter import BaseAdapter
from .remotive_adapter import RemotiveAdapter
from .rss_adapter import RSSAdapter
from .manual_adapter import ManualAdapter
from .linkedin_adapter import LinkedInAdapter

__all__ = [
    'BaseAdapter',
    'RemotiveAdapter',
    'RSSAdapter',
    'ManualAdapter',
    'LinkedInAdapter',
]

