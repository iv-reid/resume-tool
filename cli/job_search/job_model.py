"""
Job Data Models for Job Search System
Defines Job and JobSearchResult entities with markdown serialization.
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import List, Optional, Dict, Any
import re
import yaml
from pathlib import Path


@dataclass
class Job:
    """
    Job entity representing a single job posting.
    
    Attributes:
        title: Job title
        company: Company name
        location: Job location
        type: Employment type (full-time, contract, remote, etc.)
        pub_date: Publication date
        salary: Salary information (free text)
        url: Job posting URL
        source: Source identifier (remotive_api, rss:WWR, manual, etc.)
        source_id: Unique ID within the source
        tags: List of tags for categorization
        description: Full job description
        captured_at: Timestamp when page was captured (optional)
    """
    title: str
    company: str
    location: str
    type: str
    pub_date: str
    salary: str
    url: str
    source: str
    source_id: str
    tags: List[str] = field(default_factory=list)
    description: str = ""
    captured_at: Optional[datetime] = None
    
    def to_markdown(self) -> str:
        """
        Convert job to markdown format for embedding in search results.
        
        Returns:
            Markdown-formatted string representation
        """
        md = f"### {self.title}\n\n"
        md += f"**Company**: {self.company}\n"
        md += f"**Location**: {self.location}\n"
        md += f"**Type**: {self.type}\n"
        md += f"**Published**: {self.pub_date}\n"
        
        if self.salary:
            md += f"**Salary**: {self.salary}\n"
        
        md += f"**URL**: {self.url}\n"
        md += f"**Source**: {self.source}\n"
        
        if self.source_id:
            md += f"**Source ID**: {self.source_id}\n"
        
        if self.tags:
            md += f"**Tags**: {', '.join(self.tags)}\n"
        
        if self.captured_at:
            md += f"**Captured At**: {self.captured_at.isoformat()}\n"
        
        md += "\n"
        
        if self.description:
            md += f"{self.description}\n\n"
        
        return md
    
    @classmethod
    def from_markdown(cls, md_content: str, index: int = 0) -> 'Job':
        """
        Parse job from markdown format.
        
        Args:
            md_content: Markdown content containing job data
            index: Job index/number (for multiple jobs in one doc)
            
        Returns:
            Job instance parsed from markdown
        """
        # Extract fields using regex
        def extract_field(field_name: str, default: Any = None) -> Any:
            pattern = rf'\*\*{field_name}\*\*:\s*(.+)$'
            match = re.search(pattern, md_content, re.MULTILINE)
            return match.group(1).strip() if match else default
        
        # Extract title (h3 heading)
        title_match = re.search(r'^###\s+(.+)$', md_content, re.MULTILINE)
        title = title_match.group(1) if title_match else f"Job {index}"
        
        company = extract_field("Company", "")
        location = extract_field("Location", "")
        job_type = extract_field("Type", "")
        pub_date = extract_field("Published", "")
        salary = extract_field("Salary", "")
        url = extract_field("URL", "")
        source = extract_field("Source", "")
        source_id = extract_field("Source ID", "")
        
        # Extract tags
        tags_match = extract_field("Tags")
        tags = [tag.strip() for tag in tags_match.split(',')] if tags_match else []
        
        # Extract captured_at
        captured_at_str = extract_field("Captured At")
        captured_at = datetime.fromisoformat(captured_at_str) if captured_at_str else None
        
        # Extract description (everything after the metadata, before next heading or end)
        desc_match = re.search(r'\*\*Captured At\*\*:.*?\n\n(.+?)(?=\n###|$)', md_content, re.DOTALL)
        if not desc_match:
            desc_match = re.search(r'\*\*Tags\*\*:.*?\n\n(.+?)(?=\n###|$)', md_content, re.DOTALL)
        if not desc_match:
            desc_match = re.search(r'\*\*Source\*\*:.*?\n\n(.+?)(?=\n###|$)', md_content, re.DOTALL)
        
        description = desc_match.group(1).strip() if desc_match else ""
        
        return cls(
            title=title,
            company=company,
            location=location,
            type=job_type,
            pub_date=pub_date,
            salary=salary,
            url=url,
            source=source,
            source_id=source_id,
            tags=tags,
            description=description,
            captured_at=captured_at
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert job to dictionary format."""
        data = asdict(self)
        if self.captured_at:
            data['captured_at'] = self.captured_at.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Job':
        """Create job from dictionary format."""
        if 'captured_at' in data and data['captured_at']:
            data['captured_at'] = datetime.fromisoformat(data['captured_at'])
        return cls(**data)


@dataclass
class JobSearchResult:
    """
    Job search result containing query, filters, and discovered jobs.
    
    Attributes:
        search_id: Unique search identifier (e.g., SEARCH-20250101-123456)
        query: Search query text
        filters: Applied filters (location, min_salary, tags, company, limit)
        sources: List of sources searched
        jobs: List of Job objects
        created_at: Timestamp when search was executed
        error_log: List of errors encountered during search/capture
        metadata: Additional search metadata
    """
    search_id: str
    query: str
    filters: Dict[str, Any]
    sources: List[str]
    jobs: List[Job] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    error_log: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_markdown(self) -> str:
        """
        Convert entire search result to structured markdown with YAML frontmatter.
        
        Returns:
            Complete markdown document with YAML frontmatter
        """
        # YAML frontmatter
        frontmatter = {
            'search_id': self.search_id,
            'query': self.query,
            'created_at': self.created_at.isoformat(),
            'filters': self.filters,
            'sources': self.sources,
            'job_count': len(self.jobs),
            'metadata': self.metadata
        }
        
        yaml_header = yaml.dump(frontmatter, sort_keys=False, allow_unicode=True)
        
        # Markdown content
        md = "---\n"
        md += yaml_header
        md += "---\n\n"
        
        md += f"# Job Search Results: {self.query}\n\n"
        md += f"**Total Jobs Found**: {len(self.jobs)}\n"
        md += f"**Sources**: {', '.join(self.sources)}\n"
        md += f"**Created**: {self.created_at.strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        # Filters section
        if self.filters:
            md += "## Applied Filters\n\n"
            for key, value in self.filters.items():
                md += f"- **{key.replace('_', ' ').title()}**: {value}\n"
            md += "\n"
        
        # Jobs section
        md += "## Jobs\n\n"
        for i, job in enumerate(self.jobs, 1):
            job_md = job.to_markdown()
            # Add numbered header
            job_md = re.sub(r'^### (.+)$', rf'### {i}. \1', job_md, flags=re.MULTILINE)
            md += job_md
            md += "---\n\n"
        
        # Errors section
        if self.error_log:
            md += "## Errors\n\n"
            for error in self.error_log:
                md += f"- **{error.get('stage', 'unknown')}**: {error.get('url', 'N/A')}\n"
                md += f"  - {error.get('message', 'Unknown error')}\n"
            md += "\n"
        
        # Metadata section
        if self.metadata:
            md += "## Metadata\n\n"
            md += "```json\n"
            import json
            md += json.dumps(self.metadata, indent=2)
            md += "\n```\n\n"
        
        return md
    
    @classmethod
    def from_markdown(cls, md_content: str) -> 'JobSearchResult':
        """
        Parse search result from markdown with YAML frontmatter.
        
        Args:
            md_content: Markdown content with YAML frontmatter
            
        Returns:
            JobSearchResult instance
        """
        # Extract YAML frontmatter
        yaml_match = re.search(r'^---\n(.+?)\n---\n', md_content, re.DOTALL)
        if not yaml_match:
            raise ValueError("No YAML frontmatter found in markdown")
        
        frontmatter = yaml.safe_load(yaml_match.group(1))
        
        search_id = frontmatter.get('search_id', 'SEARCH-UNKNOWN')
        query = frontmatter.get('query', '')
        filters = frontmatter.get('filters', {})
        sources = frontmatter.get('sources', [])
        metadata = frontmatter.get('metadata', {})
        created_at_str = frontmatter.get('created_at')
        created_at = datetime.fromisoformat(created_at_str) if created_at_str else datetime.now()
        
        # Parse jobs from markdown
        jobs = []
        job_sections = re.split(r'\n### \d+\.\s+', md_content[yaml_match.end():])
        
        # First section might be preamble, skip if it doesn't contain job data
        for section in job_sections[1:] if job_sections else []:
            try:
                job = Job.from_markdown(f"### {section}")
                jobs.append(job)
            except Exception as e:
                # Skip malformed jobs
                continue
        
        # Parse error log
        error_log = []
        errors_section = re.search(r'##\s+Errors\n\n(.+?)(?=\n##|$)', md_content, re.DOTALL)
        if errors_section:
            error_lines = errors_section.group(1).strip().split('\n')
            current_error = {}
            for line in error_lines:
                if line.startswith('- **'):
                    # New error entry
                    if current_error:
                        error_log.append(current_error)
                    match = re.match(r'- \*\*(.+?)\*\*: (.+)$', line)
                    if match:
                        current_error = {'stage': match.group(1), 'url': match.group(2)}
                elif line.startswith('  - '):
                    # Error message
                    current_error['message'] = line[4:]
            if current_error:
                error_log.append(current_error)
        
        return cls(
            search_id=search_id,
            query=query,
            filters=filters,
            sources=sources,
            jobs=jobs,
            created_at=created_at,
            error_log=error_log,
            metadata=metadata
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert search result to dictionary format."""
        data = asdict(self)
        data['created_at'] = self.created_at.isoformat()
        data['jobs'] = [job.to_dict() for job in self.jobs]
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'JobSearchResult':
        """Create search result from dictionary format."""
        if 'created_at' in data:
            data['created_at'] = datetime.fromisoformat(data['created_at'])
        if 'jobs' in data:
            data['jobs'] = [Job.from_dict(job_dict) for job_dict in data['jobs']]
        return cls(**data)

