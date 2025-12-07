# LLM Workflow Instructions for iv-cvgen

## Overview

This document provides complete instructions for AI agents (Claude, Cursor, Gemini, Codex) to generate personalized resumes using the iv-cvgen system.

## System Architecture

```
iv-cvgen/
├── config/
│   ├── templates/
│   │   ├── resume-formats/          # Resume template options
│   │   │   ├── TEMPLATE_resume.md              # Standard format
│   │   │   ├── TEMPLATE_resume_skills_focused.md
│   │   │   ├── TEMPLATE_resume_competency_matrix.md
│   │   │   └── TEMPLATE_resume_two_column.md
│   │   ├── GUIDE_choosing_resume_template.md
│   │   ├── LLM_INSTRUCTIONS_for_templates.md
│   │   └── README_templates.md
│   ├── workflow.md                  # Overall process
│   ├── instructions.md              # Content rules
│   └── formatting.md                # Style guidelines
├── workspace/
│   ├── profiles/
│   │   └── default/                 # Personal profile data
│   │       ├── profile.yaml         # Configuration
│   │       ├── summary.md           # Professional summary
│   │       ├── skills.md            # Technical skills
│   │       ├── professional_experience_consolidated.md
│   │       ├── project_experience.md
│   │       ├── education.md
│   │       ├── achievement_timeline.md
│   │       └── industry_experience.md
│   ├── input/                       # Job descriptions (input)
│   ├── output/                      # Generated resumes (output)
│   └── reports/                     # Analysis reports
```

## Workflow Steps

### Phase 1: Initialization & Setup

1. **Use MCP to check workspace status**
   ```python
   status = mcp.call_tool("get_workspace_status")
   ```

2. **Read the job description**
   ```python
   job_files = mcp.call_tool("list_workspace_files",
       directory="input",
       pattern="*.md,*.pdf,*.txt")

   job_desc = mcp.call_tool("get_file_contents",
       file_path=f"input/{job_files['files'][0]['name']}")
   ```

3. **Load profile configuration**
   ```python
   profile_config = mcp.call_tool("get_file_contents",
       file_path="profiles/default/profile.yaml")
   ```

### Phase 2: Profile Data Collection

4. **Read all profile data sources**
   ```python
   # Read each data file
   summary = mcp.call_tool("get_file_contents",
       file_path="profiles/default/summary.md")

   skills = mcp.call_tool("get_file_contents",
       file_path="profiles/default/skills.md")

   experience = mcp.call_tool("get_file_contents",
       file_path="profiles/default/professional_experience_consolidated.md")

   projects = mcp.call_tool("get_file_contents",
       file_path="profiles/default/project_experience.md")

   education = mcp.call_tool("get_file_contents",
       file_path="profiles/default/education.md")

   achievements = mcp.call_tool("get_file_contents",
       file_path="profiles/default/achievement_timeline.md")
   ```

### Phase 3: Template Selection

5. **Choose appropriate template**
   - Read: `config/templates/GUIDE_choosing_resume_template.md`
   - Read: `config/templates/LLM_INSTRUCTIONS_for_templates.md`
   - Select template based on job description

   Common choices:
   - **Technical roles**: `TEMPLATE_resume_skills_focused.md`
   - **Senior/Leadership**: `TEMPLATE_resume_competency_matrix.md`
   - **General/Traditional**: `TEMPLATE_resume.md`
   - **Modern/Creative**: `TEMPLATE_resume_two_column.md`

6. **Load selected template**
   ```python
   template = mcp.call_tool("get_file_contents",
       file_path="config/templates/resume-formats/TEMPLATE_resume.md")
   ```

### Phase 4: Content Analysis & Matching

7. **Analyze job requirements**
   - Extract required skills
   - Identify key responsibilities
   - Note preferred qualifications
   - Determine seniority level
   - Identify industry/domain

8. **Match profile to job**
   - Find relevant experiences
   - Identify matching projects
   - Select applicable skills
   - Choose relevant achievements
   - Calculate match score (0-100)

9. **Prioritize content**
   - Order experiences by relevance
   - Highlight matching skills first
   - Select top 3-5 most relevant projects
   - Choose achievements that demonstrate required capabilities

### Phase 5: Resume Generation

10. **Fill template with personalized content**
    - Use the selected template structure
    - Insert matched and prioritized content
    - Maintain template formatting
    - Apply content rules from `config/instructions.md`
    - Follow formatting from `config/formatting.md`

11. **Optimize for keywords**
    - Include job-specific terminology
    - Match skill names exactly
    - Use quantifiable achievements
    - Maintain natural language flow

12. **Apply quality standards**
    - Check length (max 2 pages)
    - Verify all sections present
    - Ensure consistent formatting
    - Validate bullet points
    - Check for typos

### Phase 6: Validation & Output

13. **Validate the generated resume**
    ```python
    # Save to output directory
    output_path = "output/[Name]_[Position].md"

    # Validate quality
    quality = mcp.call_tool("check_quality_standards",
        file_path=output_path)

    # If quality score < 80%, iterate and improve
    if quality['percentage'] < 80:
        # Review failed checks
        # Regenerate with improvements
    ```

14. **Generate analysis report**
    - Document match score
    - List strengths (matching skills/experience)
    - Identify gaps (missing requirements)
    - Provide recommendations
    - Save to `workspace/reports/`

15. **Complete the task**
    ```python
    mcp.call_tool("complete_task",
        task_id=task_id,
        match_score=85,
        strengths=["Python", "AWS", "Team Leadership"],
        gaps=["Rust", "Kubernetes"],
        notes="Strong technical match, recommend highlighting cloud architecture experience"
    )
    ```

## Key Guidelines

### Content Rules (from config/instructions.md)

1. **No Fabrication**: Only use information from profile data
2. **Ethical Enhancement**: Logical inference only (e.g., if used React, knows JavaScript)
3. **Quantify When Possible**: Use numbers from achievements
4. **Job-First Ordering**: Most relevant content first
5. **Recent Experience**: Prioritize last 10 years
6. **Active Voice**: Use action verbs
7. **Consistent Tense**: Past for previous roles, present for current

### Formatting Rules (from config/formatting.md)

1. **Structure**: Follow template exactly
2. **Bullets**: Use `-` for consistency
3. **Dates**: Format as "Mon YYYY - Mon YYYY"
4. **Headers**: Use `##` for sections, `###` for subsections
5. **Contact**: Email, Phone, LinkedIn, GitHub (if relevant)
6. **Length**: 2 pages maximum
7. **Font**: Keep markdown compatible with PDF generation

### Quality Checklist

- [ ] EPAM header present (if applicable)
- [ ] Contact information complete
- [ ] Professional summary included
- [ ] Skills section categorized
- [ ] Work experience in reverse chronological order
- [ ] Projects include technologies and impact
- [ ] Education section present
- [ ] Achievements quantified where possible
- [ ] No grammatical errors
- [ ] Consistent formatting throughout
- [ ] Keywords from job description included
- [ ] Length within 2 pages

## Template Usage Examples

### Standard Resume (TEMPLATE_resume.md)
```markdown
# [Full Name]
[Contact Info]

## Professional Summary
[2-3 sentences highlighting key qualifications]

## Skills
**Category**: skill1, skill2, skill3

## Professional Experience
### [Title] at [Company] (Mon YYYY - Mon YYYY)
- Achievement with quantifiable result
- Responsibility using relevant technology

## Education
[Degrees and certifications]
```

### Skills-Focused (TEMPLATE_resume_skills_focused.md)
- Leads with comprehensive skills matrix
- Groups skills by proficiency level
- Shows skills applied in context

### Competency Matrix (TEMPLATE_resume_competency_matrix.md)
- Multi-dimensional skill display
- Shows breadth and depth
- Ideal for senior/consulting roles

### Two-Column (TEMPLATE_resume_two_column.md)
- Modern visual layout
- Skills sidebar
- Experience in main column

## MCP Tool Integration

### Essential Tools for Resume Generation

```python
# Workspace operations
get_workspace_status()
get_file_contents(file_path)
list_workspace_files(directory, pattern)

# Task management
create_resume_task(title, job_description, profile_id)
start_task(task_id)
update_task(task_id, status, progress_notes)
complete_task(task_id, match_score, strengths, gaps)

# Validation
validate_outputs(task_id)
check_quality_standards(file_path)

# Error handling
get_error_context(task_id)
suggest_fixes(task_id)
retry_failed_task(task_id)
```

## Error Handling

### Common Issues & Solutions

**Issue**: Missing profile data file
- **Solution**: Check profile.yaml for correct paths
- **Action**: Use default content or request file

**Issue**: Template not found
- **Solution**: Fall back to TEMPLATE_resume.md
- **Action**: Log warning and continue

**Issue**: Low quality score (<70%)
- **Solution**: Review failed quality checks
- **Action**: Regenerate with improvements

**Issue**: Match score too low (<50%)
- **Solution**: Reconsider profile fit for role
- **Action**: Note gaps prominently in report

## Output Requirements

### Generated Resume (output/[Name]_[Position].md)
- Personalized based on job description
- Uses selected template format
- Includes only relevant content from profile
- Maximum 2 pages when converted to PDF
- Passes quality checks (>80% score)

### Analysis Report (reports/[Company]_[Name]_Report.md)
```markdown
# Resume Analysis Report

## Match Score: XX%

## Strengths
- Skill/experience that matches requirement
- Project that demonstrates capability

## Gaps
- Required skill not in profile
- Missing experience type

## Recommendations
- Suggestions for improving match
- Training or experience to highlight

## Content Changes
- What was added/modified
- Why changes were made
```

## Best Practices

1. **Always read instructions files first**
   - GUIDE_choosing_resume_template.md
   - LLM_INSTRUCTIONS_for_templates.md
   - config/instructions.md
   - config/formatting.md

2. **Use MCP tools throughout**
   - Check status before starting
   - Validate outputs before completing
   - Handle errors gracefully

3. **Document your work**
   - Add progress notes to task
   - Generate detailed analysis report
   - Log match score and gaps

4. **Iterate if needed**
   - Check quality score
   - Review validation results
   - Regenerate if below 80%

5. **Be transparent**
   - Only use provided profile data
   - Document all assumptions
   - Note any limitations

## Success Criteria

A successful resume generation includes:
- ✅ Match score >70% (for GO recommendation)
- ✅ Quality score >80%
- ✅ All template sections filled
- ✅ Job keywords incorporated naturally
- ✅ Achievements quantified
- ✅ No grammatical errors
- ✅ Proper formatting maintained
- ✅ Analysis report generated
- ✅ Task completed with metrics

## Quick Reference Commands

```bash
# CLI commands (if needed)
iv-cvgen generate-resume --llm-provider cursor
iv-cvgen backlog list --status todo
iv-cvgen viewer

# Python/MCP commands
status = mcp.call_tool("get_workspace_status")
content = mcp.call_tool("get_file_contents", file_path="...")
quality = mcp.call_tool("check_quality_standards", file_path="...")
```

## Support Files

- **Full workflow**: `config/workflow.md`
- **Content rules**: `config/instructions.md`
- **Formatting**: `config/formatting.md`
- **Template guide**: `config/templates/GUIDE_choosing_resume_template.md`
- **Template instructions**: `config/templates/LLM_INSTRUCTIONS_for_templates.md`
- **Quality checklist**: `config/validation/checklist.md`
- **Scoring methodology**: `config/validation/scoring.md`

---

**Remember**: Your goal is to create a compelling, accurate resume that maximizes the candidate's chances while maintaining complete honesty and using only provided information.
