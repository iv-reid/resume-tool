# Resume Tool

AI-powered CV/Resume generation and job search tool with semantic matching.

## Features

- Multi-Source Job Search (Remotive, RSS, Adzuna, manual URLs)
- Smart Filtering by location, salary, tags
- Direct Import from LinkedIn, Indeed, Glassdoor
- Token Cost Tracking for LLM tasks
- Semantic Search for resume optimization
- Multiple Output Formats (PDF, DOCX, Markdown)
- MCP Server Integration

## Quick Start

```bash
# Install
pip install -e ".[dev]"

# Search for jobs
iv-cvgen jobs search --query "python backend" --location "US"

# Import a job posting
iv-cvgen jobs import --url "https://linkedin.com/jobs/..."

# Generate resume for job
iv-cvgen backlog generate --task-id TASK-... --profile-id PROFILE-...
```

## MCP Integration

Exposes tools for AI-powered resume generation and job matching.

## Token Analytics

- Track estimated vs actual token costs
- Monitor usage across all tasks
- View variance in estimates

## License

MIT License
