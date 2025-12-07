# Profile and Template Organization Guide

## Overview

Your templates and personal data have been organized into a structured system that LLMs can easily use to generate personalized resumes.

## Directory Structure

```
iv-cvgen/
├── config/
│   ├── templates/
│   │   ├── resume-formats/              # Resume template options
│   │   │   ├── TEMPLATE_resume.md              # Standard format ⭐
│   │   │   ├── TEMPLATE_resume_skills_focused.md   # Technical roles
│   │   │   ├── TEMPLATE_resume_competency_matrix.md # Senior positions
│   │   │   ├── TEMPLATE_resume_two_column.md       # Modern layout
│   │   │   └── TEMPLATE_cover_letter.md            # Cover letter
│   │   ├── GUIDE_choosing_resume_template.md   # How to pick template
│   │   ├── LLM_INSTRUCTIONS_for_templates.md   # Usage instructions
│   │   └── README_templates.md                 # Template overview
│   └── LLM_WORKFLOW_INSTRUCTIONS.md           # Complete workflow guide
│
└── workspace/
    ├── profiles/
    │   └── default/                        # Your profile data
    │       ├── profile.yaml                # Configuration file
    │       ├── summary.md                  # Professional summary
    │       ├── skills.md                   # All your skills
    │       ├── professional_experience_consolidated.md  # Work history
    │       ├── project_experience.md       # Project details
    │       ├── education.md                # Education & certifications
    │       ├── achievement_timeline.md     # Notable achievements
    │       └── industry_experience.md      # Industry expertise
    │
    ├── input/          # Place job descriptions here
    ├── output/         # Generated resumes appear here
    └── reports/        # Analysis reports appear here
```

## What Each File Contains

### Profile Data (workspace/profiles/default/)

| File | Purpose | Content |
|------|---------|---------|
| **profile.yaml** | Configuration | Template preferences, formatting options |
| **summary.md** | Professional summary | 2-3 paragraph career overview |
| **skills.md** | Technical skills | Programming languages, tools, frameworks |
| **professional_experience_consolidated.md** | Work history | All previous positions with details |
| **project_experience.md** | Projects | Detailed project descriptions with tech stack |
| **education.md** | Education | Degrees, certifications, training |
| **achievement_timeline.md** | Achievements | Notable accomplishments with dates |
| **industry_experience.md** | Domain expertise | Industries and domains you've worked in |

### Resume Templates (config/templates/resume-formats/)

| Template | Best For | Key Features |
|----------|----------|--------------|
| **TEMPLATE_resume.md** | General use, traditional industries | Standard professional format |
| **TEMPLATE_resume_skills_focused.md** | Technical roles | Skills prominently displayed |
| **TEMPLATE_resume_competency_matrix.md** | Senior/consulting roles | Multi-dimensional skills view |
| **TEMPLATE_resume_two_column.md** | Modern companies | Visual, contemporary layout |
| **TEMPLATE_cover_letter.md** | Application packages | Personalized cover letter |

## How LLMs Use This System

### 1. Task Creation
When you create a task (via CLI or MCP), specify:
```bash
iv-cvgen backlog create "Generate resume for TechCorp Senior Dev" \
    --job-description workspace/input/techcorp_job.pdf \
    --profile-id default \
    --priority high
```

### 2. LLM Reads Configuration
The LLM will:
1. Read `workspace/profiles/default/profile.yaml` for preferences
2. Load all profile data files
3. Read the job description from `workspace/input/`

### 3. Template Selection
Based on:
- Job description requirements
- Profile preferences in profile.yaml
- Guidance from `GUIDE_choosing_resume_template.md`

### 4. Resume Generation
The LLM:
1. Analyzes job requirements
2. Matches your profile data to requirements
3. Selects most relevant experiences and projects
4. Fills chosen template with personalized content
5. Optimizes for job keywords
6. Validates quality

### 5. Output
- Generated resume → `workspace/output/[Name]_[Position].md`
- Analysis report → `workspace/reports/[Company]_[Name]_Report.md`

## Using with Claude (MCP)

Once Claude is connected via MCP, you can say:

### Check Setup
```
Check my profile data and templates are properly organized
```

### Generate Resume
```
Generate a resume for the TechCorp Senior Developer position using my default profile.
Use the skills-focused template since it's a technical role.
```

### Review Templates
```
Show me what resume templates are available and recommend one for a DevOps Engineer role
```

### Update Profile
```
Read my current professional summary and suggest improvements based on modern trends
```

## Customization

### Adding New Templates

1. Create new template file in `config/templates/resume-formats/`
2. Follow existing template structure
3. Update `workspace/profiles/default/profile.yaml` to include it

### Creating Additional Profiles

```bash
# Create new profile
mkdir -p workspace/profiles/senior-dev
cp workspace/profiles/default/profile.yaml workspace/profiles/senior-dev/
# Copy and modify data files as needed
```

### Updating Profile Data

Simply edit the markdown files in `workspace/profiles/default/`:
```bash
# Update your skills
notepad workspace/profiles/default/skills.md

# Add new project
notepad workspace/profiles/default/project_experience.md
```

## Configuration Options (profile.yaml)

### Template Preferences
```yaml
preferences:
  default_template: "TEMPLATE_resume_skills_focused.md"  # Change default
```

### Formatting
```yaml
formatting:
  max_pages: 2
  font_size: 11
  include_photo: false
```

### Content
```yaml
content:
  max_projects: 5               # Limit projects shown
  experience_years_cutoff: 10   # Only show last 10 years
```

### Optimization
```yaml
optimization:
  prioritize_recent_experience: true
  match_keywords_from_job: true
  highlight_achievements: true
```

## Workflow Example

### Manual Workflow
```bash
# 1. Place job description
cp ~/Downloads/job_description.pdf workspace/input/

# 2. Generate resume
iv-cvgen generate-resume --llm-provider cursor

# 3. View result
iv-cvgen viewer
```

### MCP Workflow (with Claude)
```
You: "I have a new job description in workspace/input/techcorp.pdf.
     Generate a resume targeting this Senior Python Developer role."

Claude: [Uses MCP to]:
  1. Read job description
  2. Load your profile data
  3. Select appropriate template
  4. Generate tailored resume
  5. Validate quality
  6. Save to output/

Claude: "Resume generated! Match score: 87%
        Strong alignment with Python, AWS, and team leadership requirements.
        Minor gap in Rust experience (listed as preferred).
        Resume saved to: workspace/output/YourName_Senior_Python_Developer.md"
```

## Quality Assurance

The system automatically:
- ✅ Validates all required sections present
- ✅ Checks formatting consistency
- ✅ Ensures 2-page limit
- ✅ Verifies contact information
- ✅ Calculates match score (0-100)
- ✅ Identifies strengths and gaps
- ✅ Generates detailed analysis report

## Maintenance

### Regular Updates
1. **Skills** - Add new technologies as you learn them
2. **Projects** - Document completed projects
3. **Achievements** - Record accomplishments with metrics
4. **Experience** - Update job history

### Version Control
Consider tracking your profile data with git:
```bash
cd workspace/profiles/default/
git init
git add .
git commit -m "Initial profile data"
```

## Troubleshooting

### Issue: LLM can't find profile data
**Solution**: Check that files exist in `workspace/profiles/default/`

### Issue: Wrong template used
**Solution**: Edit `profile.yaml` to set preferred template

### Issue: Generated resume too long
**Solution**: Adjust `max_projects` and `experience_years_cutoff` in profile.yaml

### Issue: Missing required sections
**Solution**: Check template file and ensure all sections are present

## Next Steps

1. **Review your profile data** in `workspace/profiles/default/`
2. **Update profile.yaml** with your preferences
3. **Test with a job description**:
   ```bash
   # Place a job description in workspace/input/
   iv-cvgen generate-resume --llm-provider cursor
   ```
4. **Review the output** in `workspace/output/`
5. **Iterate** based on results

## Additional Resources

- **Complete Workflow**: [config/LLM_WORKFLOW_INSTRUCTIONS.md](config/LLM_WORKFLOW_INSTRUCTIONS.md)
- **Template Selection**: [config/templates/GUIDE_choosing_resume_template.md](config/templates/GUIDE_choosing_resume_template.md)
- **MCP Setup**: [README_MCP_SETUP.md](README_MCP_SETUP.md)
- **MCP Tools**: [docs/MCP_AGENT_TOOLS.md](docs/MCP_AGENT_TOOLS.md)

---

Your profile data and templates are now organized and ready for LLM-powered resume generation! 🚀
