# Resume Generation - Agent Instructions

**Version**: 1.0.0
**Task ID**: {{task_id}}
**Task Type**: {{task_type}}
**Priority Level**: {{priority}}
**Generated**: {{timestamp}}

## Objective
Generate a personalized, ATS-optimized resume for the candidate profile **{{profile_id}}** tailored to the specific job requirements.

## Context
- **Profile ID**: {{profile_id}}
- **Job Description**: {{job_description}}
- **Priority**: {{priority}} {{#if high_priority}}⚡ **HIGH PRIORITY - Expedited processing required**{{/if}}
- **Estimated Time**: {{estimated_hours}} hours
{{#if has_dependencies}}
- **Dependencies**: Must complete tasks {{dependencies}} before starting
{{/if}}

## Step-by-Step Instructions

### Phase 1: Job Requirements Analysis
1. **Read the job description** from the input directory
   - Path: `workspace/input/` (look for job description files)
   - Extract required skills, preferred skills, and experience level
   - Identify key technologies and frameworks mentioned

2. **Categorize requirements**
   - Required (must-have) skills
   - Preferred (nice-to-have) skills
   - Experience level expectations
   - Leadership/soft skills requirements

{{#if high_priority}}
3. **PRIORITY MODE**: Focus on top 5 most critical requirements only
{{/if}}

### Phase 2: Profile Analysis & Matching
1. **Load candidate profile** (ID: {{profile_id}})
   - Path: `workspace/profiles/{{profile_id}}/` or `workspace/input/`
   - Parse candidate's skills, experience, and projects

2. **Skill matching**
   - Map candidate skills to job requirements
   - Calculate match percentage for each requirement
   - Identify skill gaps and overlaps

3. **Experience analysis**
   - Review work history for relevant experience
   - Identify transferable skills
   - Note achievements that align with job needs

### Phase 3: Resume Generation
1. **Use the ivai template**
   - Template location: `{{template_path}}`
   - Follow ivai branding guidelines strictly

2. **Content prioritization**
   - Lead with most relevant experience
   - Highlight skills that match job requirements
   - Emphasize achievements with measurable impact

3. **Skills section**
   - Categorize skills (Technical, Leadership, Tools, etc.)
   - Prioritize job-relevant skills at the top
   - Include proficiency levels where appropriate

4. **Experience section**
   - Focus on relevant projects and roles
   - Use action verbs and quantifiable results
   - Align project descriptions with job requirements

5. **ATS Optimization**
   - Include keywords from job description naturally
   - Use standard section headers
   - Avoid tables, images, or complex formatting
   - Ensure proper heading hierarchy

### Phase 4: Quality Validation
1. **Run validation checklist**
   - Location: `{{validation_path}}`
   - Verify all 100+ quality checkpoints
   - Ensure ivai branding standards

2. **Content review**
   - Check for grammar and spelling
   - Verify professional tone
   - Confirm all sections are complete

3. **Match score validation**
   - Minimum required match score: {{min_match_score}}%
   - If below threshold, enhance relevant sections

{{#if high_priority}}
4. **PRIORITY MODE**: If match score > {{min_match_score}}%, proceed immediately to finalization
{{/if}}

### Phase 5: Report Generation & Finalization
1. **Create summary report**
   - Output path: `workspace/reports/{{report_filename}}`
   - Include match analysis and recommendations
   - Document all changes made to original CV

2. **Generate final outputs**
   - Markdown resume: `workspace/output/{{output_filename}}`
   - PDF resume: Convert markdown to PDF with ivai styling

3. **Update task status**
   - Mark task as 'done'
   - Add completion notes with key metrics
   - Record actual time spent

## Quality Criteria (MUST MEET)
✓ Match score ≥ {{min_match_score}}%
✓ ATS optimization ≥ 95%
✓ All required sections present
✓ ivai branding compliant
✓ No spelling/grammar errors
✓ Professional formatting throughout
✓ Quantifiable achievements included
✓ Keywords naturally integrated

## Output Requirements
**Required Files:**
1. `workspace/output/{{output_filename}}` - Final resume (Markdown)
2. `workspace/output/{{output_filename}}.pdf` - Final resume (PDF)
3. `workspace/reports/{{report_filename}}` - Summary report

**Task Updates:**
- Update task status to 'done'
- Add completion notes with:
  - Final match score
  - Time spent
  - Key optimizations made
  - Any challenges encountered

## Resources & References
- **Resume Template**: `{{template_path}}`
- **Validation Checklist**: `{{validation_path}}`
- **Formatting Guidelines**: `config/formatting.md`
- **Workflow Documentation**: `config/workflow.md`
- **Content Rules**: `config/instructions.md`

## Error Handling
{{#if has_dependencies}}
- ⚠️ **BLOCKED**: Ensure dependencies ({{dependencies}}) are completed first
- If dependencies not done, update task status to 'blocked' and wait
{{/if}}

- **Profile not found**: Update task to 'blocked', add note requesting profile
- **Job description unclear**: Request clarification, update task with questions
- **Validation failures**: Document issues, iterate improvements
- **Low match score (<{{min_match_score}}%)**: Enhance relevant sections or flag for review

## Time Management
- **Estimated**: {{estimated_hours}} hours
{{#if high_priority}}
- **PRIORITY**: Target 50% faster completion while maintaining quality
{{/if}}
- **Track actual time** and update task metadata

## Success Indicators
✅ Resume meets all quality criteria
✅ Match score exceeds minimum threshold
✅ All output files generated
✅ Task updated with completion metrics
✅ Summary report provides clear value proposition

---
*Generated from template: resume_generation v1.0.0*
*Task: {{task_id}} - {{task_title}}*
*Priority: {{priority}} | Assignee: {{assignee}}*
*Generated at: {{timestamp}}*
