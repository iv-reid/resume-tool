# Adding New Job Search Sources

This guide explains how to add new job APIs to the multi-source job search system.

## Architecture Overview

The job search system uses an **adapter pattern** where each source (API, RSS feed, etc.) is wrapped in an adapter that:
1. Fetches jobs from the source
2. Normalizes the data to a standard format
3. Returns a list of job dictionaries

All adapters inherit from `BaseAdapter` and implement the `fetch()` method.

## Current Sources

✅ **Already Implemented:**
- **Remotive** - Free API, no authentication required
- **RSS** - Works with any RSS feed (WeWorkRemotely, RemoteOK, etc.)
- **Adzuna** - Free tier API key required
- **Manual** - User-provided job postings
- **LinkedIn** - Refusal-only adapter (ToS compliance)

## Quick Start: Adding a New Source

### Step 1: Create the Adapter File

Create a new file: `cli/job_search/source_adapters/your_source_adapter.py`

```python
"""
Your Source API Adapter
Fetches jobs from Your Source API.
"""

from typing import List, Dict, Any, Optional
import requests
from datetime import datetime

from .base_adapter import BaseAdapter
from cli.logger import CVProcessorLogger


class YourSourceAdapter(BaseAdapter):
    """
    Adapter for Your Source job search API.
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the adapter.
        
        Args:
            api_key: API key (if required)
        """
        super().__init__()
        self.name = 'your_source'
        self.api_key = api_key
        self.base_url = "https://api.yoursource.com/jobs"
        self.logger = CVProcessorLogger()

    def fetch(
        self,
        query: Optional[str] = None,
        limit: int = 50,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Fetch jobs from Your Source.
        
        Args:
            query: Search query string
            limit: Maximum number of jobs to return
            **kwargs: Additional parameters (location, salary_min, etc.)
            
        Returns:
            List of job dictionaries in standard format
        """
        try:
            # Build parameters
            params = {
                'api_key': self.api_key,  # If required
                'query': query,
                'limit': limit
            }
            
            # Add any source-specific parameters from kwargs
            if 'location' in kwargs:
                params['location'] = kwargs['location']
            if 'salary_min' in kwargs:
                params['salary_min'] = kwargs['salary_min']
            
            # Make API request
            response = requests.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # Parse jobs from response
            jobs = []
            for job_data in data.get('jobs', [])[:limit]:
                normalized_job = self._normalize_job(job_data)
                if normalized_job:
                    jobs.append(normalized_job)
            
            self.logger.logger.info(f"Fetched {len(jobs)} jobs from Your Source")
            return jobs
            
        except requests.RequestException as e:
            self.logger.logger.error(f"Error fetching from Your Source: {e}")
            return []
        except Exception as e:
            self.logger.logger.error(f"Unexpected error in Your Source adapter: {e}")
            return []

    def _normalize_job(self, raw_job: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Normalize Your Source job data to standard format.
        
        Args:
            raw_job: Raw job data from Your Source
            
        Returns:
            Normalized job dictionary or None if invalid
            
        Standard Format:
        {
            'title': str,
            'company': str,
            'location': str,
            'type': str,  # e.g., "Full-time", "Remote"
            'pub_date': str,  # ISO format datetime
            'salary': str,  # e.g., "$100k - $150k"
            'url': str,
            'source': str,  # Must match adapter name
            'source_id': str,  # Unique ID within source
            'tags': List[str],
            'description': str
        }
        """
        try:
            return {
                'title': raw_job.get('title', ''),
                'company': raw_job.get('company', {}).get('name', 'Unknown'),
                'location': raw_job.get('location', {}).get('city', 'Remote'),
                'type': raw_job.get('employment_type', 'Full-time'),
                'pub_date': raw_job.get('created_at', datetime.now().isoformat()),
                'salary': self._format_salary(raw_job.get('salary')),
                'url': raw_job.get('url', ''),
                'source': 'your_source_api',  # Must match source name
                'source_id': str(raw_job.get('id', '')),
                'tags': raw_job.get('tags', []),
                'description': raw_job.get('description', '')
            }
        except Exception as e:
            self.logger.logger.warning(f"Error normalizing Your Source job: {e}")
            return None
    
    def _format_salary(self, salary_data: Any) -> str:
        """
        Format salary data into readable string.
        
        Args:
            salary_data: Raw salary data (varies by API)
            
        Returns:
            Formatted salary string
        """
        if not salary_data:
            return ""
        
        # Adapt this to your API's salary format
        if isinstance(salary_data, dict):
            min_sal = salary_data.get('min')
            max_sal = salary_data.get('max')
            if min_sal and max_sal:
                return f"${min_sal:,} - ${max_sal:,}"
        elif isinstance(salary_data, (int, float)):
            return f"${int(salary_data):,}"
        
        return ""

```

### Step 2: Register in __init__.py

Add your adapter to `cli/job_search/source_adapters/__init__.py`:

```python
"""
Source Adapters for Job Search
Various adapters to fetch jobs from different sources.
"""

from .base_adapter import BaseAdapter
from .remotive_adapter import RemotiveAdapter
from .rss_adapter import RSSAdapter
from .manual_adapter import ManualAdapter
from .linkedin_adapter import LinkedInAdapter
from .your_source_adapter import YourSourceAdapter  # Add this

__all__ = [
    'BaseAdapter',
    'RemotiveAdapter',
    'RSSAdapter',
    'ManualAdapter',
    'LinkedInAdapter',
    'YourSourceAdapter',  # Add this
]
```

### Step 3: Initialize in JobCollector

Register your adapter in `cli/job_search/job_collector.py`:

```python
def _initialize_adapters(self):
    """Initialize all available source adapters."""
    # ... existing adapters ...
    
    # Your Source (if configured)
    try:
        from .source_adapters.your_source_adapter import YourSourceAdapter
        api_key = self.config.get_api_key('your_source')
        if api_key:
            self.adapters['your_source_api'] = YourSourceAdapter(api_key=api_key)
        else:
            self.logger.logger.warning("Your Source API credentials not configured")
    except ImportError:
        pass
```

### Step 4: Update Configuration (Optional)

Add API keys to `config/job_search.yaml`:

```yaml
api_keys:
  adzuna_app_id: ""
  adzuna_api_key: ""
  your_source_api_key: ""  # Add this

defaults:
  sources:
    - remotive_api
    - your_source_api  # Add if you want it as default
  limit: 50
  output_dir: "workspace/job_searches"
```

### Step 5: Update Requirements

If your source needs a new dependency, add it to `requirements.txt`:

```txt
requests>=2.31.0
# ... existing packages ...
your-source-sdk>=1.0.0  # Add this if needed
```

## Testing Your New Source

```bash
# Search with your new source
iv-cvgen jobs search --query "python developer" --sources your_source_api --limit 10

# Mix with other sources
iv-cvgen jobs search --query "backend engineer" --sources remotive_api,your_source_api

# Add filters
iv-cvgen jobs search --query "data engineer" --sources your_source_api --location "US" --min-salary 120000
```

## Popular Free APIs to Consider

1. **GitHub Jobs API** - No longer available, but archived
2. **Stack Overflow Jobs** - No longer available
3. **Remote.co** - RSS feeds available
4. **FlexJobs** - Paid API
5. **Indeed** - Requires partnership
6. **Glassdoor** - Requires partnership
7. **Reed.co.uk** - UK-focused, requires API key
8. **SerpAPI** - Google Jobs scraping (paid)
9. **JOBBLE** - Australian focus, has API
10. **Jora** - International, some RSS feeds

## Best Practices

1. **Error Handling**: Always catch and log errors gracefully
2. **Rate Limiting**: Respect API rate limits
3. **Timeouts**: Use appropriate timeouts (30s recommended)
4. **Data Validation**: Validate fields before normalizing
5. **Logging**: Log successful fetches and errors
6. **Documentation**: Document API requirements in the docstring
7. **Testing**: Test with various queries and filters

## Example: Real API Implementation

See existing adapters for complete examples:
- **Remotive**: `cli/job_search/source_adapters/remotive_adapter.py` (no auth)
- **Adzuna**: `cli/job_search/source_adapters/adzuna_adapter.py` (API key auth)
- **RSS**: `cli/job_search/source_adapters/rss_adapter.py` (feed-based)

## Advanced Features

### Async/Concurrent Requests

For APIs that support it, consider using `asyncio` and `aiohttp`:

```python
import asyncio
import aiohttp

async def fetch(self, query: Optional[str] = None, limit: int = 50, **kwargs):
    async with aiohttp.ClientSession() as session:
        # Make async requests
        pass
```

### Pagination

Handle paginated results:

```python
def fetch(self, query: Optional[str] = None, limit: int = 50, **kwargs):
    all_jobs = []
    page = 1
    
    while len(all_jobs) < limit:
        params = {..., 'page': page}
        response = requests.get(self.base_url, params=params)
        jobs = response.json().get('results', [])
        
        if not jobs:
            break
            
        all_jobs.extend(jobs)
        page += 1
    
    return all_jobs[:limit]
```

## Support

For questions or issues, check:
- Existing adapter implementations
- BaseAdapter documentation
- JobCollector architecture
- GitHub issues
