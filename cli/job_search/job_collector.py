"""
Job Collector - Main Orchestration Engine
Coordinates source adapters, filtering, capture, and storage for job search.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
import re

from .job_model import Job, JobSearchResult
from .job_store import JobSearchStore
from .filters import JobFilter
from .capture import CaptureEngine
from .job_config import JobSearchConfig
from .source_adapters import (
    BaseAdapter,
    RemotiveAdapter,
    RSSAdapter,
    ManualAdapter,
    LinkedInAdapter
)

try:
    from .source_adapters.adzuna_adapter import AdzunaAdapter
    ADZUNA_AVAILABLE = True
except ImportError:
    ADZUNA_AVAILABLE = False

from cli.logger import CVProcessorLogger


def generate_search_id() -> str:
    """
    Generate a unique search ID.
    
    Returns:
        Search ID in format SEARCH-YYYYMMDD-HHMMSS
    """
    now = datetime.now()
    return f"SEARCH-{now.strftime('%Y%m%d-%H%M%S')}"


class JobCollector:
    """
    Main job collection orchestrator.
    
    Coordinates:
    - Source adapters (API, RSS, Manual)
    - Filtering logic
    - Content capture (Markdown/PDF)
    - Storage (markdown files with git tracking)
    - LinkedIn compliance checks
    """

    def __init__(self, config: Optional[JobSearchConfig] = None, store: Optional[JobSearchStore] = None):
        """
        Initialize job collector.
        
        Args:
            config: Job search configuration
            store: Job search storage
        """
        self.config = config or JobSearchConfig()
        self.store = store or JobSearchStore()
        self.logger = CVProcessorLogger()
        
        # Initialize components
        self.filter = JobFilter()
        
        # Initialize source adapters
        self.adapters: Dict[str, BaseAdapter] = {}
        self._initialize_adapters()

    def _initialize_adapters(self):
        """Initialize all available source adapters."""
        # Remotive
        self.adapters['remotive_api'] = RemotiveAdapter()
        
        # RSS
        rss_feeds = self.config.get_rss_feeds()
        if rss_feeds:
            self.adapters['rss'] = RSSAdapter(feed_config=rss_feeds)
        
        # Manual
        self.adapters['manual'] = ManualAdapter()
        
        # LinkedIn (refusal only)
        self.adapters['linkedin'] = LinkedInAdapter()
        
        # Adzuna (if configured)
        if ADZUNA_AVAILABLE:
            api_keys = self.config.get_api_key('adzuna')
            if api_keys and isinstance(api_keys, tuple):
                app_id, api_key = api_keys
                self.adapters['adzuna_api'] = AdzunaAdapter(app_id=app_id, api_key=api_key)
            else:
                self.logger.logger.warning("Adzuna API credentials not configured")

    def search(
        self,
        query: str = "",
        filters: Optional[Dict[str, Any]] = None,
        sources: Optional[List[str]] = None,
        outputs: Optional[Dict[str, Any]] = None,
        search_id: Optional[str] = None
    ) -> JobSearchResult:
        """
        Execute a complete job search workflow.
        
        Args:
            query: Search query string
            filters: Filter dictionary (location, min_salary, tags, company, limit)
            sources: List of source names to use
            outputs: Output configuration (capture_md, capture_pdf, outdir)
            search_id: Optional search ID (auto-generated if not provided)
            
        Returns:
            JobSearchResult object with all discovered jobs
        """
        # Generate search ID if not provided
        if not search_id:
            search_id = generate_search_id()
        
        # Default sources
        if not sources:
            defaults = self.config.get_defaults()
            sources = defaults.get('sources', ['remotive_api'])
        
        # Default filters
        if not filters:
            filters = {}
        
        # Default outputs
        if not outputs:
            outputs = {'capture_md': False, 'capture_pdf': False}
        
        self.logger.logger.info(f"Starting search {search_id}: query='{query}', sources={sources}")
        
        # Check for LinkedIn in sources and refuse if present
        if any('linkedin' in src.lower() for src in sources):
            error_msg = "❌ LinkedIn cannot be used as a search source. Use 'manual' source with individual URLs instead."
            self.logger.logger.error(error_msg)
            raise ValueError(error_msg)
        
        # Fetch jobs from all sources
        all_jobs = []
        errors = []
        
        for source_name in sources:
            if source_name not in self.adapters:
                self.logger.logger.warning(f"Unknown source: {source_name}")
                errors.append({
                    'stage': 'fetch_source',
                    'url': '',
                    'message': f"Unknown source: {source_name}"
                })
                continue
            
            adapter = self.adapters[source_name]
            
            try:
                # Build fetch parameters
                fetch_params = {
                    'query': query,
                    'limit': filters.get('limit', 50)
                }
                
                # Add any source-specific parameters
                fetch_params.update({k: v for k, v in filters.items() if k not in ['limit', 'location', 'min_salary', 'tags', 'company']})
                
                # Fetch jobs
                raw_jobs = adapter.fetch(**fetch_params)
                
                # Convert to Job objects
                for raw_job in raw_jobs:
                    try:
                        job = Job.from_dict(raw_job)
                        all_jobs.append(job)
                    except Exception as e:
                        self.logger.logger.warning(f"Error creating Job from raw data: {e}")
                        errors.append({
                            'stage': 'normalize_job',
                            'url': raw_job.get('url', ''),
                            'message': str(e)
                        })
                
                self.logger.logger.info(f"Fetched {len(raw_jobs)} jobs from {source_name}")
                
            except ValueError as e:
                # LinkedIn refusal or other validation errors
                self.logger.logger.error(f"Error fetching from {source_name}: {e}")
                errors.append({
                    'stage': 'fetch_source',
                    'url': '',
                    'message': str(e)
                })
            except Exception as e:
                self.logger.logger.error(f"Unexpected error fetching from {source_name}: {e}")
                errors.append({
                    'stage': 'fetch_source',
                    'url': '',
                    'message': str(e)
                })
        
        # Apply filters
        filtered_jobs = self.filter.filter_jobs(
            all_jobs,
            query=query,
            location=filters.get('location'),
            min_salary=filters.get('min_salary'),
            tags=filters.get('tags'),
            company=filters.get('company'),
            limit=filters.get('limit')
        )
        
        # Capture content if requested
        if outputs.get('capture_md') or outputs.get('capture_pdf'):
            self._capture_job_content(filtered_jobs, outputs, errors)
        
        # Create search result
        result = JobSearchResult(
            search_id=search_id,
            query=query,
            filters=filters,
            sources=sources,
            jobs=filtered_jobs,
            created_at=datetime.now(),
            error_log=errors,
            metadata={
                'raw_job_count': len(all_jobs),
                'capture_enabled': outputs.get('capture_md', False) or outputs.get('capture_pdf', False)
            }
        )
        
        # Save to storage
        try:
            self.store.save_search_result(result, commit_message=f"Save search {search_id}")
            self.logger.logger.info(f"Saved search {search_id} with {len(filtered_jobs)} jobs")
        except Exception as e:
            self.logger.logger.error(f"Error saving search result: {e}")
            errors.append({
                'stage': 'save_result',
                'url': '',
                'message': str(e)
            })
        
        return result

    def _capture_job_content(
        self,
        jobs: List[Job],
        outputs: Dict[str, Any],
        errors: List[Dict[str, Any]]
    ):
        """
        Capture Markdown/PDF content for jobs.
        
        Args:
            jobs: List of Job objects
            outputs: Output configuration
            errors: Error log to append to
        """
        if not outputs.get('capture_md') and not outputs.get('capture_pdf'):
            return
        
        self.logger.logger.info(f"Starting content capture for {len(jobs)} jobs")
        
        # Initialize capture engine
        capture_engine = CaptureEngine(self.config)
        
        try:
            # Use context manager
            with capture_engine:
                for job in jobs:
                    if not job.url:
                        continue
                    
                    try:
                        # Capture both formats
                        md_content, pdf_content, error_info = capture_engine.capture_both(job.url)
                        
                        # Save captured content
                        if md_content:
                            md_path = self.store.save_captured_content(job.url, md_content, 'md')
                            job.captured_at = datetime.now()
                            job.description = md_content[:1000] + "..." if len(md_content) > 1000 else md_content
                            self.logger.logger.debug(f"Saved MD for {job.url}")
                        
                        if pdf_content:
                            pdf_path = self.store.save_captured_content(job.url, pdf_content, 'pdf')
                            self.logger.logger.debug(f"Saved PDF for {job.url}")
                        
                        # Add error if capture failed
                        if error_info:
                            errors.append(error_info)
                    
                    except Exception as e:
                        self.logger.logger.warning(f"Error capturing {job.url}: {e}")
                        errors.append({
                            'stage': 'capture',
                            'url': job.url,
                            'message': str(e)
                        })
        
        except Exception as e:
            self.logger.logger.error(f"Error initializing capture engine: {e}")
            errors.append({
                'stage': 'capture_init',
                'url': '',
                'message': str(e)
            })

