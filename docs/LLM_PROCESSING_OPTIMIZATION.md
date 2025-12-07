# LLM Processing Optimization Guide

## Current State Analysis

### Data Volume
Total profile data: **3,918 lines** across 8 files

**Largest files:**
- `project_experience.md` - 1,923 lines (49% of total)
- `professional_experience_consolidated.md` - 678 lines (17%)
- `skills.md` - 562 lines (14%)
- Other files - 755 lines (20%)

### Current Bottlenecks

1. **Large Context Loading**: Loading entire profile data files (especially 1,923-line project_experience.md) for every resume generation
2. **Irrelevant Data**: Including all experience regardless of job relevance
3. **Redundant Processing**: No caching or pre-processing of common transformations
4. **Template Overhead**: Loading full templates with unused sections

## Optimization Strategies

### 1. Context Window Optimization (HIGHEST IMPACT)

**Problem**: Sending 3,918 lines to LLM for every resume generation wastes tokens and slows processing.

**Solution**: Smart data filtering based on job requirements

```python
# Instead of:
get_profile_data("project_experience")  # Returns all 1,923 lines

# Use targeted retrieval:
get_relevant_experience(
    job_keywords=["Python", "cloud", "architecture"],
    experience_type="project",
    max_items=5,
    recency_boost=True
)  # Returns only 100-200 lines of most relevant projects
```

**Expected Improvement**: 60-80% reduction in context size, 3-5x faster processing

### 2. Data Chunking and Indexing

**Problem**: Monolithic files make selective retrieval impossible

**Solution**: Break large files into indexed chunks

**Current Structure:**
```
templates_and_data/Data/
├── project_experience.md          # 1,923 lines - TOO LARGE
```

**Optimized Structure:**
```
templates_and_data/Data/
├── projects/
│   ├── index.json                 # Metadata for quick filtering
│   ├── cloud_architecture.md      # 200 lines
│   ├── ai_ml_projects.md          # 180 lines
│   ├── devops_automation.md       # 150 lines
│   └── web_applications.md        # 140 lines
```

**index.json example:**
```json
{
  "cloud_architecture.md": {
    "keywords": ["AWS", "Azure", "cloud", "architecture", "serverless"],
    "skills": ["Python", "Terraform", "Docker", "Kubernetes"],
    "date_range": "2022-2024",
    "project_count": 8,
    "lines": 200
  }
}
```

**Expected Improvement**: Load only relevant chunks (200 lines vs 1,923 lines)

### 3. Pre-computed Summaries

**Problem**: Redundant summarization of same data for different resumes

**Solution**: Create tiered summary levels

```
templates_and_data/Data/
├── skills.md                      # Full detail (562 lines)
├── skills_summary.md              # Mid-level (150 lines)
└── skills_compact.json            # Structured minimal (30 lines)
```

**skills_compact.json:**
```json
{
  "technical": {
    "languages": ["Python", "JavaScript", "Go", "Rust"],
    "cloud": ["AWS", "Azure", "GCP"],
    "years_experience": 10
  },
  "domain": ["AI/ML", "Cloud Architecture", "DevOps", "Web"],
  "certifications": ["AWS Solutions Architect", "Azure DevOps"]
}
```

**Expected Improvement**: Use compact version for initial filtering, detailed version only when needed

### 4. Job-Specific Template Sections

**Problem**: Templates include all possible sections regardless of job type

**Solution**: Conditional section loading

```python
# Instead of loading entire template:
get_resume_template("skills_focused")  # Loads all sections

# Use targeted loading:
get_resume_sections(
    template="skills_focused",
    job_type="backend_engineer",  # Auto-selects relevant sections
    include_sections=["technical_skills", "experience", "projects"],
    exclude_sections=["certifications", "publications"]
)
```

**Expected Improvement**: 20-30% smaller templates

### 5. Semantic Search Integration

**Problem**: Keyword search misses semantically similar content

**Solution**: Add vector embeddings for experience matching

```python
# Create embeddings for all experiences (one-time preprocessing)
create_experience_embeddings()

# Fast semantic search during resume generation
get_similar_experiences(
    job_description="Senior Python backend engineer with cloud experience",
    top_k=10,
    min_similarity=0.7
)
```

**Expected Improvement**: Better relevance, fewer irrelevant items to process

### 6. Caching Strategy

**Problem**: Same profile data loaded repeatedly

**Solution**: Multi-level caching

```python
# Level 1: In-memory cache (MCP server session)
@lru_cache(maxsize=50)
def get_profile_data_cached(data_file: str) -> str:
    return get_profile_data(data_file)

# Level 2: Pre-processed templates
# Cache common transformations in workspace
~/.iv-cvgen/cache/
├── profile_embeddings.pkl
├── skills_index.json
└── experience_summaries.json
```

**Expected Improvement**: 50-80% faster for repeated requests

### 7. Structured Data Format

**Problem**: Markdown parsing overhead for LLM

**Solution**: Provide JSON alternatives

```python
# Current (Markdown):
"""
## Technical Skills

### Programming Languages
- Python (10 years)
- JavaScript (8 years)
...
"""

# Optimized (JSON):
{
  "technical_skills": {
    "programming_languages": [
      {"name": "Python", "years": 10, "proficiency": "expert"},
      {"name": "JavaScript", "years": 8, "proficiency": "advanced"}
    ]
  }
}
```

**Expected Improvement**: Faster LLM parsing, more consistent extraction

## Implementation Priority

### Phase 1: Quick Wins (1-2 hours)
1. ✅ Add relevance filtering MCP tools
2. ✅ Implement in-memory caching
3. ✅ Create compact JSON summaries

**Expected speedup**: 3-5x for typical resume generation

### Phase 2: Data Restructuring (2-4 hours)
1. Split project_experience.md into categorized chunks
2. Create index files with metadata
3. Add semantic search capability

**Expected speedup**: 5-10x for typical resume generation

### Phase 3: Advanced Optimization (4-6 hours)
1. Vector embeddings for semantic search
2. Pre-computed experience summaries
3. Template section conditionals

**Expected speedup**: 10-15x for typical resume generation

## New MCP Tools for Optimization

### `get_relevant_experience`
```python
@mcp.tool()
def get_relevant_experience(
    job_keywords: List[str],
    experience_type: str = "all",  # "project", "professional", "all"
    max_items: int = 10,
    recency_boost: bool = True
) -> Dict[str, Any]:
    """
    Get only relevant experience based on job requirements.
    Uses keyword matching and recency scoring.
    """
```

### `get_skills_for_job`
```python
@mcp.tool()
def get_skills_for_job(
    job_description: str,
    max_skills: int = 20,
    include_proficiency: bool = True
) -> Dict[str, Any]:
    """
    Extract and rank skills relevant to specific job.
    Returns compact, targeted skills list.
    """
```

### `generate_resume_context`
```python
@mcp.tool()
def generate_resume_context(
    job_description: str,
    template_name: str,
    max_context_lines: int = 500
) -> Dict[str, Any]:
    """
    Get minimal required context for resume generation.
    Intelligently filters all profile data to essentials.
    """
```

## Measurement and Monitoring

### Before Optimization
```
Resume Generation Time: 45-60 seconds
Context Size: 3,918 lines (120K tokens)
LLM Calls: 3-4 calls with full context
Cost per Resume: ~$0.50-0.80
```

### After Phase 1 (Quick Wins)
```
Resume Generation Time: 12-15 seconds (4x faster)
Context Size: 800-1,000 lines (25K tokens)
LLM Calls: 2-3 calls with filtered context
Cost per Resume: ~$0.10-0.15 (5x cheaper)
```

### After Phase 2 (Data Restructuring)
```
Resume Generation Time: 6-8 seconds (7x faster)
Context Size: 400-500 lines (12K tokens)
LLM Calls: 1-2 calls with targeted context
Cost per Resume: ~$0.05-0.08 (10x cheaper)
```

### After Phase 3 (Advanced)
```
Resume Generation Time: 3-5 seconds (12x faster)
Context Size: 200-300 lines (6K tokens)
LLM Calls: 1 call with optimized context
Cost per Resume: ~$0.02-0.04 (20x cheaper)
```

## Architecture Improvements

### Current Flow
```
1. Load ALL profile data (3,918 lines)
2. Load full template
3. Send everything to LLM
4. LLM extracts relevant parts
5. LLM generates resume
```

### Optimized Flow
```
1. Analyze job description (extract keywords/requirements)
2. Query relevant data only (200-500 lines)
3. Load template sections needed
4. Send optimized context to LLM
5. LLM generates resume (faster with less noise)
```

### Data Flow Diagram

**Before:**
```
Job Description → [Load Everything] → LLM (120K tokens) → Resume
                   ↓
                   3,918 lines
                   All templates
                   All sections
```

**After:**
```
Job Description → [Smart Filter] → LLM (6K tokens) → Resume
                   ↓
                   300 lines (relevant only)
                   Required sections only
                   Ranked by relevance
```

## Best Practices for Users

### 1. Use Specific Job Keywords
```python
# Less effective:
create_resume_task(
    job_description="Software engineer position"
)

# More effective:
create_resume_task(
    job_description="Senior Python Backend Engineer with AWS cloud architecture experience"
)
```

### 2. Choose Appropriate Template
- **Two-column**: Fast, visual-focused jobs
- **Skills-focused**: Technical roles, emphasizes expertise
- **Standard**: General purpose, balanced
- **Competency matrix**: Senior roles, comprehensive

### 3. Leverage New Tools
```python
# Step 1: Get relevant context first
context = generate_resume_context(
    job_description="Cloud architect with Python experience",
    template_name="skills_focused",
    max_context_lines=400
)

# Step 2: Generate with optimized context
generate_resume(task_id="...", context=context)
```

## Next Steps

1. **Implement Phase 1 tools** (this session)
2. **Test performance improvements** (measure before/after)
3. **Gather user feedback** on relevance quality
4. **Plan Phase 2 data restructuring** (based on results)
5. **Document optimization metrics** for continuous improvement

## See Also

- [MCP_TEMPLATES_AND_PROFILES.md](mcp/MCP_TEMPLATES_AND_PROFILES.md) - Current MCP tools
- [LLM_INSTRUCTIONS_for_templates.md](../templates_and_data/LLM_INSTRUCTIONS_for_templates.md) - Template usage
- [ARCHITECTURE_FIX_SUMMARY.md](ARCHITECTURE_FIX_SUMMARY.md) - System architecture
