# MCP-Based Instruction System Design

## Analysis: Should Instructions Be Housed in MCP?

### ✅ **Strong YES** - Here's Why:

#### **Benefits**

1. **Centralized Management**
   - Single source of truth for all agent instructions
   - Version control for instruction changes
   - Easy updates without code deployment

2. **Context-Aware Instructions**
   - Instructions tailored to specific task types
   - Dynamic based on task priority, complexity, profile
   - Task metadata informs instruction generation

3. **Consistency & Quality**
   - All agents get same instructions for same task types
   - Prevents instruction drift across agents
   - Easier to maintain quality standards

4. **Traceability**
   - Track which instructions were used for which tasks
   - Audit trail of instruction versions
   - Link task outcomes to instruction quality

5. **Flexibility**
   - A/B test different instruction approaches
   - Customize per agent capabilities
   - Support multiple instruction formats (markdown, JSON, etc.)

6. **Discoverability**
   - Agents can query available instruction types
   - Self-documenting system
   - New agents can onboard easily

#### **Potential Concerns (and Solutions)**

| Concern | Solution |
|---------|----------|
| Coupling between tasks and instructions | Use template-based system with clear interfaces |
| Instruction versioning complexity | Git-based storage with semantic versioning |
| Performance overhead | Cache frequently used instructions |
| Instruction size limits | Support references to external detailed docs |

### **Verdict: Highly Recommended** ✓

## 2. Implementation Approach

### **Architecture Overview**

```
┌─────────────────────────────────────────────────────────┐
│                    MCP Server                           │
├─────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────┐   │
│  │         Instruction Manager                     │   │
│  │  ┌───────────────┐  ┌───────────────┐          │   │
│  │  │  Templates    │  │  Generator    │          │   │
│  │  │  Store        │  │  Engine       │          │   │
│  │  └───────────────┘  └───────────────┘          │   │
│  └─────────────────────────────────────────────────┘   │
│                          │                              │
│  ┌─────────────────────────────────────────────────┐   │
│  │              MCP Tools                          │   │
│  │  • get_task_instructions                        │   │
│  │  • list_instruction_templates                   │   │
│  │  • create_instruction_template                  │   │
│  │  • update_instruction_template                  │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
                          │
                          ▼
        ┌─────────────────────────────────────┐
        │   workspace/backlog/instructions/   │
        │   ├── templates/                    │
        │   │   ├── resume_generation.md      │
        │   │   ├── job_analysis.md           │
        │   │   └── cv_review.md              │
        │   └── generated/                    │
        │       └── [task-id]-instructions.md │
        └─────────────────────────────────────┘
```

### **Storage Structure**

```
workspace/backlog/instructions/
├── templates/                          # Instruction templates
│   ├── resume_generation.md           # Template for resume tasks
│   ├── job_analysis.md                # Template for job matching
│   ├── cv_optimization.md             # Template for CV improvements
│   └── template_metadata.json         # Template registry
├── generated/                          # Generated instructions per task
│   ├── TASK-123-instructions.md
│   └── TASK-124-instructions.md
└── contexts/                           # Context files for agents
    ├── claude_context_template.md
    └── cursor_context_template.md
```

### **Instruction Template Format**

```markdown
# {{task_type}} - Agent Instructions

**Version**: {{version}}
**Task Type**: {{task_type}}
**Priority Level**: {{priority}}
**Complexity**: {{complexity}}

## Objective
{{objective_description}}

## Context
- **Profile ID**: {{profile_id}}
- **Job Description**: {{job_description_summary}}
- **Required Skills**: {{required_skills}}
- **Priority**: {{priority}}

## Step-by-Step Instructions

### Phase 1: Analysis
1. Review the job description at `{{job_description_path}}`
2. Analyze required vs preferred skills
3. Identify key requirements and match criteria
{{#if high_priority}}
4. **HIGH PRIORITY**: Focus on speed while maintaining quality
{{/if}}

### Phase 2: Profile Matching
1. Load profile from `{{profile_path}}`
2. Map candidate skills to job requirements
3. Calculate match scores for each requirement

### Phase 3: Resume Generation
1. Use template at `config/templates/template-cv.md`
2. Prioritize relevant experience
3. Optimize for ATS compatibility

### Phase 4: Quality Validation
1. Run validation checklist at `config/validation/checklist.md`
2. Verify EPAM branding standards
3. Check formatting and completeness

### Phase 5: Finalization
1. Generate PDF output
2. Create summary report
3. Update task status to 'done'

## Quality Criteria
- Match score > {{min_match_score}}%
- ATS optimization > 95%
- All required sections present
- EPAM branding compliant

## Output Requirements
- Refined resume: `workspace/output/{{output_filename}}`
- Summary report: `workspace/reports/{{report_filename}}`
- Update task with completion notes

## Resources
- Template: `{{template_path}}`
- Validation: `{{validation_path}}`
- Formatting: `config/formatting.md`

## Error Handling
{{#if has_dependencies}}
- Ensure dependencies {{dependencies}} are completed
{{/if}}
- If profile not found, update task status to 'blocked'
- If validation fails, document issues in task metadata

## Estimated Time
{{estimated_hours}} hours

---
*Generated from template: {{template_name}} v{{template_version}}*
*Task ID: {{task_id}}*
*Generated at: {{timestamp}}*
```

### **Implementation Components**

#### **1. Instruction Manager** (`cli/instruction_manager.py`)
- Load and manage instruction templates
- Generate task-specific instructions
- Template variable substitution
- Version management

#### **2. MCP Tools** (add to `mcp/server.py`)
- `get_task_instructions`: Get instructions for a specific task
- `list_instruction_templates`: List available templates
- `create_instruction_template`: Create new template
- `update_instruction_template`: Update existing template

#### **3. Template Engine**
- Variable substitution (Jinja2-style)
- Conditional sections based on task attributes
- Dynamic content generation
- Multi-format support (markdown, JSON, YAML)

### **Usage Flow**

```python
# Agent workflow with MCP-served instructions

# 1. Agent creates task
task = server.call_tool("create_resume_task",
    title="Generate Senior Dev Resume",
    job_description="Senior Python Developer...",
    profile_id="profile_001",
    priority="high"
)

# 2. Agent requests instructions for this task
instructions = server.call_tool("get_task_instructions",
    task_id=task['task_id']
)

# Instructions returned:
{
    "task_id": "TASK-123",
    "template_name": "resume_generation",
    "template_version": "1.2.0",
    "instructions_markdown": "# Resume Generation - Agent Instructions\n...",
    "instructions_json": {
        "phases": [
            {"name": "Analysis", "steps": [...]},
            {"name": "Profile Matching", "steps": [...]},
            ...
        ],
        "quality_criteria": {...},
        "resources": {...}
    },
    "generated_at": "2025-10-27T13:00:00",
    "file_path": "workspace/backlog/instructions/generated/TASK-123-instructions.md"
}

# 3. Agent executes instructions

# 4. Agent completes task
server.call_tool("complete_task",
    task_id=task['task_id']
)
```

### **Advanced Features**

#### **1. Instruction Versioning**
```json
{
  "template_name": "resume_generation",
  "versions": {
    "1.0.0": "Initial version",
    "1.1.0": "Added ATS optimization steps",
    "1.2.0": "Enhanced quality criteria"
  },
  "current_version": "1.2.0"
}
```

#### **2. Agent-Specific Instructions**
```python
instructions = server.call_tool("get_task_instructions",
    task_id="TASK-123",
    agent_type="claude"  # Returns Claude-optimized instructions
)
```

#### **3. Instruction Analytics**
```python
# Track instruction effectiveness
stats = server.call_tool("get_instruction_stats",
    template_name="resume_generation"
)
# Returns:
# - Tasks completed successfully
# - Average completion time
# - Quality scores
# - Most common errors
```

#### **4. Dynamic Instruction Updates**
```python
# Update template based on learnings
server.call_tool("update_instruction_template",
    template_name="resume_generation",
    version="1.3.0",
    changes={
        "add_section": {
            "phase": "Quality Validation",
            "step": "Check for keyword density"
        }
    }
)
```

### **Benefits in Practice**

1. **Agent Onboarding**: New agent joins → queries available templates → gets complete instructions
2. **Task Execution**: Agent gets task → retrieves instructions → executes → reports back
3. **Quality Improvement**: Analyze task outcomes → update instructions → all future tasks benefit
4. **A/B Testing**: Test two instruction versions → compare outcomes → adopt better version
5. **Compliance**: Ensure all agents follow company standards → audit trail available

### **Integration Points**

```python
# In BacklogManager - auto-generate instructions on task creation
def create_task(self, ...):
    task = Task(...)

    # Generate instructions if template exists
    if self.instruction_manager.has_template(task_type):
        instructions = self.instruction_manager.generate_instructions(task)
        task.metadata['instructions_path'] = instructions.file_path
        task.metadata['instructions_version'] = instructions.version

    return task
```

## 3. Implementation Priority

### **Phase 1 (MVP)**: Basic Instruction Serving
- [ ] Create `InstructionManager` class
- [ ] Add 3 MCP tools (get, list, create templates)
- [ ] Create 2-3 instruction templates
- [ ] Store generated instructions with tasks

### **Phase 2**: Template Engine
- [ ] Variable substitution
- [ ] Conditional sections
- [ ] Multi-format output (MD, JSON)

### **Phase 3**: Advanced Features
- [ ] Versioning system
- [ ] Agent-specific instructions
- [ ] Analytics and tracking
- [ ] Template updates and A/B testing

## 4. Example Templates

Would create:
- `resume_generation.md` - Full 5-phase resume generation
- `job_analysis.md` - Job description analysis and matching
- `cv_optimization.md` - CV quality improvement
- `batch_processing.md` - Multiple CV processing
- `quality_review.md` - Resume quality validation

Each with dynamic sections based on:
- Task priority (high priority = faster approach)
- Task complexity (simple vs complex jobs)
- Profile completeness (missing data = different steps)
- Dependencies (blocked = different instructions)
