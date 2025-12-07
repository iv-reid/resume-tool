# MCP Templates and Profile Data Tools

The iv-cvgen MCP server now provides direct access to resume templates and profile data from the `templates_and_data` folder.

## Template Management Tools

### `list_resume_templates`
List all available resume templates.

**Returns:**
- Count of available templates
- Template names and file paths
- Link to template selection guide

**Example:**
```
Use mcp__list_resume_templates to see available resume templates
```

### `get_resume_template`
Get the full contents of a specific resume template.

**Parameters:**
- `template_name` (string): Name of the template
  - Options: "resume", "competency_matrix", "skills_focused", "two_column", "cover_letter"

**Returns:**
- Full template content in Markdown format
- Template metadata

**Example:**
```
Use mcp__get_resume_template with template_name="skills_focused" to get the skills-focused template
```

### `get_template_guide`
Get the complete template selection guide.

**Returns:**
- Full guide content explaining how to choose the right template
- Template comparison and recommendations

**Example:**
```
Use mcp__get_template_guide to understand which template to use
```

### `get_llm_template_instructions`
Get specific instructions for LLMs on how to use the templates.

**Returns:**
- Detailed instructions for populating templates
- Best practices and formatting guidelines

**Example:**
```
Use mcp__get_llm_template_instructions to learn how to properly use these templates
```

## Profile Data Access Tools

### `list_profile_data_files`
List all available profile data files.

**Returns:**
- Count of data files
- File names, paths, and sizes
- Available data categories

**Example:**
```
Use mcp__list_profile_data_files to see what profile data is available
```

**Available Data Files:**
- `skills.md` - Comprehensive skills matrix
- `professional_experience_consolidated.md` - Work history
- `project_experience.md` - Project portfolio
- `achievement_timeline.md` - Key achievements
- `industry_experience.md` - Industry knowledge
- `education.md` - Educational background
- `summary.md` - Professional summary
- `personal_projects.md` - Personal projects

### `get_profile_data`
Get the contents of a specific profile data file.

**Parameters:**
- `data_file` (string): Name of the data file (with or without .md extension)
  - Examples: "skills", "professional_experience_consolidated", "achievements"

**Returns:**
- Full file content
- File metadata

**Example:**
```
Use mcp__get_profile_data with data_file="skills" to get the complete skills data
```

### `search_profile_data`
Search across all profile data files for a keyword.

**Parameters:**
- `keyword` (string): Keyword to search for

**Returns:**
- List of files containing the keyword
- Matching lines with context
- Match count per file

**Example:**
```
Use mcp__search_profile_data with keyword="Python" to find all Python-related experience
```

## Workflow Examples

### Example 1: Generate Skills-Focused Resume

```
1. Use mcp__get_template_guide to understand template options
2. Use mcp__get_resume_template with template_name="skills_focused"
3. Use mcp__get_profile_data with data_file="skills"
4. Use mcp__get_profile_data with data_file="professional_experience"
5. Populate the template with the profile data
```

### Example 2: Find Relevant Experience

```
1. Use mcp__search_profile_data with keyword="cloud architecture"
2. Review matching files and line numbers
3. Use mcp__get_profile_data to get full context from relevant files
4. Extract relevant experience for job application
```

### Example 3: Create Cover Letter

```
1. Use mcp__get_resume_template with template_name="cover_letter"
2. Use mcp__get_llm_template_instructions for guidance
3. Use mcp__get_profile_data with data_file="achievement_timeline"
4. Use mcp__get_profile_data with data_file="summary"
5. Populate cover letter with achievements and summary
```

## Data Structure

### Templates Location
```
templates_and_data/
├── TEMPLATE_resume.md
├── TEMPLATE_resume_competency_matrix.md
├── TEMPLATE_resume_skills_focused.md
├── TEMPLATE_resume_two_column.md
├── TEMPLATE_cover_letter.md
├── GUIDE_choosing_resume_template.md
├── LLM_INSTRUCTIONS_for_templates.md
└── README_templates.md
```

### Profile Data Location
```
templates_and_data/Data/
├── skills.md
├── professional_experience_consolidated.md
├── project_experience.md
├── achievement_timeline.md
├── industry_experience.md
├── education.md
├── summary.md
└── personal_projects.md
```

## Tool Count Update

With these additions, the iv-cvgen MCP server now provides **28 tools**:

**Original Tools (17):**
- Task management (7 tools)
- Resume generation (3 tools)
- Workspace management (3 tools)
- Instruction management (2 tools)
- System info (2 tools)

**Template & Profile Tools (7):**
- Template management (4 tools)
- Profile data access (3 tools)

**NEW: Performance Optimization Tools (3):**
- `get_relevant_experience` - Targeted experience filtering
- `get_skills_for_job` - Job-specific skills extraction
- `generate_resume_context` - Complete optimized context (3-10x faster)

## Best Practices

1. **Template Selection:**
   - Always check the guide first: `mcp__get_template_guide`
   - Consider the job type and requirements
   - Match template to experience level

2. **Profile Data:**
   - Use search to find relevant experience: `mcp__search_profile_data`
   - Load full context only when needed
   - Cross-reference multiple data files for complete picture

3. **Content Generation:**
   - Follow LLM instructions: `mcp__get_llm_template_instructions`
   - Maintain template structure
   - Customize content while preserving format

## Performance Optimization Tools

### `get_relevant_experience`
Get only relevant experience based on job requirements. Uses keyword matching and recency scoring.

**Parameters:**
- `job_keywords` (list): Keywords to match (e.g., ["Python", "cloud", "AWS"])
- `experience_type` (string): "project", "professional", or "all" (default: "all")
- `max_items` (int): Maximum items to return (default: 10)
- `recency_boost` (bool): Boost score for recent experiences (default: true)

**Returns:**
- Filtered and ranked experience items
- Total lines (vs 3,918 full dataset)
- Relevance scores and matched keywords

**Example:**
```
Use mcp__get_relevant_experience with job_keywords=["Python", "cloud", "AWS"], max_items=5
```

**Performance:** Returns 200-500 lines instead of 3,918 lines (5-20x reduction)

### `get_skills_for_job`
Extract and rank skills relevant to specific job. Returns compact, targeted list.

**Parameters:**
- `job_description` (string): Job description or requirements
- `max_skills` (int): Maximum skills to return (default: 20)
- `include_proficiency` (bool): Include proficiency levels (default: true)

**Returns:**
- Compact skills list with categories
- Relevance scores
- Optimization metrics

**Example:**
```
Use mcp__get_skills_for_job with job_description="Senior Python Backend Engineer with cloud experience"
```

**Performance:** Returns 20 targeted skills instead of full 562-line file (28x reduction)

### `generate_resume_context`
**MOST OPTIMIZED** - Get minimal required context for resume generation.

**Parameters:**
- `job_description` (string): Job description to match
- `template_name` (string): Resume template (default: "resume")
- `max_context_lines` (int): Maximum context lines (default: 500)

**Returns:**
- Complete optimized context bundle
- Skills, experience, summary, education
- Optimization metrics with estimated speedup

**Example:**
```
Use mcp__generate_resume_context with job_description="Cloud Solutions Architect with Python expertise", max_context_lines=400
```

**Performance:**
- Returns 300-500 lines vs 3,918 full dataset
- **3-10x faster** resume generation
- **5-20x cheaper** LLM costs
- Better relevance and quality

## Optimization Best Practices

1. **Use Optimized Tools First**
   ```
   # Instead of loading all data:
   mcp__get_profile_data("project_experience")  # 1,923 lines

   # Use optimized retrieval:
   mcp__get_relevant_experience(["Python", "AWS"])  # 200-400 lines
   ```

2. **Generate Complete Context**
   ```
   # Best practice - one optimized call:
   mcp__generate_resume_context(job_description, template_name, 500)

   # Returns everything needed for resume generation
   ```

3. **Iterate with Smaller Contexts**
   - Start with `max_context_lines=300` for fast iteration
   - Increase to 500 if more detail needed
   - Maximum 800 for comprehensive resumes

## See Also

- [LLM_PROCESSING_OPTIMIZATION.md](../LLM_PROCESSING_OPTIMIZATION.md) - Complete optimization guide
- [MCP_QUICK_START.md](../../MCP_QUICK_START.md) - General MCP usage
- [README.md](README.md) - MCP documentation index
- [templates_and_data/README_templates.md](../../templates_and_data/README_templates.md) - Template details
