# ivai CV Processing - Cursor Context

## Instructions for AI Agent

You are working with the ivai CV Processing Tool. Please execute the complete 5-phase workflow as specified in the configuration files.

### Current Workspace: C:\code\gen-cv-main

### Files to Process:
- Job Description: workspace/input/
- Candidate CVs: workspace/input/

### Workflow Instructions:
1. Read all files in config/ folder completely
2. Execute the 5-phase workflow from config/workflow.md
3. Process all CVs in workspace/input/ against the job description
4. Generate outputs in workspace/output/ and workspace/reports/

### Key Commands:
- Clean workspace: `python3 tools/scripts/cleanup_files.py`
- Convert files: Use tools/scripts/convert_*.py
- Generate PDFs: `python3 tools/scripts/convert_md_to_pdf.py`

### Critical Requirements:
- Follow config/instructions.md for content transformation
- Apply config/validation/checklist.md for quality control
- Use config/templates/ for output formatting
- Generate both MD and PDF outputs

Please start by reading the configuration files and then execute the workflow.
