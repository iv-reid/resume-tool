# Personalized Resume Generation Instructions

## **PROJECT STRUCTURE & FILE ORGANIZATION**

### **Folder Structure & File Naming**

**Folder Organization**:
- **`workspace/input/`** folder: Personal CV and job description files
- **`workspace/temp/`** folder: Working files during processing - **CRITICAL**: Do NOT remove temporary converted files (user may want to review them)
- **`workspace/output/`** folder: Final tailored resume deliverables (MD and PDF)
- **`workspace/reports/`** folder: Job match analysis and personal branding reports
- **`workspace/profiles/`** folder: Personal profile data and preferences
- **`tools/scripts/`** folder: Conversion tools and utilities
- **`config/`** folder: Instructions, templates, and workflow documentation

**File Naming Conventions**:
- **Output Resume Files**: `workspace/output/<First Name> <Last Name> - <Target Position>.md|pdf`
  - Use target position title from job description
  - Examples: "John Smith - Senior Software Engineer.md", "Jane Doe - Product Manager.pdf"
- **Personal Reports**: `workspace/reports/<First Name> <Last Name> - <Company> <Position> - Analysis.md`
- **Job Match Reports**: `workspace/reports/<Company> - <Position> - Match Analysis.md`
- **CRITICAL**: MD files should NOT include "REFINED" in filename

### **File Conversion Scripts**
**Available Converters**:
- **DOCX→MD**: `python3 tools/scripts/convert_docx_to_md.py <input> <output>`
- **TXT→MD**: `python3 tools/scripts/convert_txt_to_md.py <input> <output>`  
- **PDF→MD**: `python3 tools/scripts/convert_pdf_to_md.py <input> <output>`
- **MD→PDF**: `python3 tools/scripts/convert_md_to_pdf.py "workspace/output/<Name>.md" "workspace/output/<Name>.pdf"`

**Features**: Preserves structure, handles multiple formats, includes fallback methods

## **CORE EXECUTION PRINCIPLES**

### **1. Personalized Workflow Compliance**
- **5-Phase Process**: ALWAYS follow the complete 5-phase workflow (Profile Intake → Job Analysis → Personal Matching → Resume Generation → Validation & Output)
- **Single-Person Focus**: Process one personal profile against one job description for maximum customization
- **Job-Specific Tailoring**: Every element of the resume must align with the specific job requirements
- **Automated Processing**: Process the personalized resume automatically through to finalization without manual intervention

### **2. Job-First Personalization Approach**
- **Priority Rule**: Every decision must consider job requirements first, personal experience second
- **Relevance Priority**: Prioritize job relevance over chronological order (projects ordered by job alignment first, then recency)
- **Personal Branding**: Ensure consistent personal brand messaging throughout the resume
- **ATS Optimization**: Optimize for applicant tracking systems while maintaining human readability

### **3. Ethical Content Constraints**
- **NEVER** fabricate certificates, skills, technologies, or project experiences
- **Only** work with data provided in the original personal CV
- **May** highlight missing context from supporting information
- **Must NOT** invent facts that cannot be confidently proven
- **Can** suggest additions but user must explicitly approve them
- **CRITICAL**: MUST NOT add any quantifiable metrics to ANY sections of the resume unless they are provided (or clearly assumed from context with HIGH predictability) by relevant experience in the original CV
- **CRITICAL**: For summary section, MUST highlight relevant skills and experience from the personal profile and adjust to position requirements, but MUST NOT invent any statements that are not present in the initial CV until assumed from context with HIGH chance

### **4. Personalized Processing Standards**
- **Multi-Format Support**: Handle TXT, DOCX, PDF, and MD input files using appropriate conversion scripts
- **Single-Person Processing**: Support processing of one personal CV against one job description
- **Input Requirements**: Single JD + Single personal CV
- **Processing**: Personalized resume transformation using job-specific optimization rules
- **Output**: Tailored resume (MD + PDF) + personal match analysis + job alignment report
- **Standards**: Job-specific transformation rules, personal branding consistency, ATS optimization

## **TEMPLATE COMPLIANCE & STRUCTURE**

### **Template & Formatting Compliance**
- **Template Compliance**: Follow exact structures for section organization, content placement, and personal branding header
- **Formatting Compliance**: Apply all visual styling requirements for professional presentation and ATS optimization
- **Content Quality**: Apply all transformation rules from this document with job-specific customization
- **Personal Branding**: Maintain consistent personal brand messaging throughout all sections

## **CONTENT TRANSFORMATION PRINCIPLES**

### **Allowed Assumptions (HIGH CONFIDENCE)**

**Core Principle**: When a candidate explicitly mentions a role, technology, methodology, or domain in their CV, you may logically infer the standard knowledge, skills, and practices that role/technology typically requires or involves.

**Role-Based Knowledge Inference**:
- **Leadership/Management Roles** → Standard leadership skills (mentoring, delegation, coordination, decision-making)
- **Specialized Technical Roles** → Domain-specific expertise and related ecosystem knowledge
- **Process-Oriented Roles** → Methodology knowledge and best practices associated with that role

**Technology Stack Knowledge Inference**:
- **Frameworks/Libraries** → Understanding of underlying technologies, design patterns, and ecosystem
- **Architectural Patterns** → Related system design knowledge, communication protocols, and implementation practices
- **Tools/Platforms** → Associated workflows, methodologies, and technical capabilities

**Domain & Industry Knowledge Inference**:
- **Industry Experience** → Standard practices, compliance requirements, and domain-specific challenges
- **Methodology Experience** → Related processes, ceremonies, and best practices

**Application Guidelines**:
- Base inferences on industry-standard expectations for roles/technologies
- Only assume knowledge that is typically required or naturally developed through using that role/technology
- Focus on foundational knowledge rather than advanced specializations
- Maintain connection between original CV content and inferred knowledge

### **Forbidden Assumptions (LOW CONFIDENCE)**
- **Specific Metrics**: MUST NOT assume user counts, uptime percentages, performance improvements unless explicitly stated
- **Scale Indicators**: MUST NOT assume "serving X users", "processing Y data points" without public source verification
- **Business Impact**: MUST NOT assume revenue increases, cost savings, or ROI metrics unless provided
- **Time Metrics**: MUST NOT assume "reduced time by X%", "improved efficiency by Y%" without original CV data
- **Team Sizes**: MUST NOT assume team composition beyond what's explicitly stated in original CV

### **Quantification Guidelines**

**CORE RULE**: Only use data provided in original CV or logical assumptions with HIGH confidence.

**Safe Transformations**:
- "Improved [process]" → "Significantly improved [process]"
- "Led team of [X]" → "Led team of [X] with leadership and coordination experience"  
- "Used [technology]" → "Demonstrated [technology] expertise with [standard ecosystem knowledge]"
- "Worked with [pattern/methodology]" → "[Pattern/methodology] experience with [industry-standard practices]"
- "[Role title]" → "[Role title] with [typical role responsibilities and skills]"

**FORBIDDEN**: Never invent specific metrics (percentages, user counts, time improvements, revenue figures)

**When in Doubt**: Use qualitative terms ("significantly", "substantially", "considerably") and maintain original phrasing.

### **Transformation Examples**

✅ **ALLOWED TRANSFORMATIONS**:
- "Led team of 3 engineers" → "Led team of 3 engineers with leadership, mentoring, and coordination experience"
- "Used Spring Boot" → "Spring Framework expertise through Spring Boot implementation"
- "Worked in Agile environment" → "Agile methodology experience with Scrum/Kanban practices"
- "Implemented microservices" → "Microservices architecture experience with distributed systems knowledge"
- "Product Owner role" → "Product Owner experience with backlog management and stakeholder coordination"
- "Used Jenkins" → "CI/CD pipeline experience with deployment automation"

❌ **FORBIDDEN TRANSFORMATIONS**:
- "Optimized system" → CANNOT become "improved performance by 40%" 
- "E-commerce platform" → CANNOT become "serving 1M+ users"
- "Reduced deployment time" → CANNOT assume specific time improvements
- "Used React" → CANNOT become "built applications with 10,000+ users"
- "Managed team" → CANNOT become "increased team productivity by 25%"

## **PRE-PROCESSING REQUIREMENTS**

### **Job Description Analysis**
- Extract: company, role title, required skills, preferred skills, seniority indicators, company culture
- Identify role type: **Technical** (IC focus), **Leadership** (team/people focus), **Hybrid** (both)
- Note industry/domain: Finance, Healthcare, E-commerce, etc.
- Flag critical keywords for job relevance and ATS optimization
- Analyze company values and culture fit indicators
- Identify growth opportunities and career progression signals

### **Personal Profile Classification**
- **Determine seniority**: Junior (0-3 years), Mid (3-7 years), Senior (7-12 years), Principal (12+ years)
- **CRITICAL SENIORITY RULE**: Always use the candidate's actual seniority level from their current role in the final resume
- **Identify primary strength**: Technical depth, Leadership, Architecture, Delivery, etc.
- **Map experience domains** to job requirements and identify transferable skills
- **Personal Brand Analysis**: Identify unique value propositions and differentiators
- **Career Story Analysis**: Understand career progression and transition patterns

## **CONTENT TRANSFORMATION RULES**

### **1. General Quality Standards**
- **Grammar & Spelling**: Use automated correction, ensure professional tone
- **Technology Names**: Standardize casing (Git, JavaScript, MongoDB, JWT, PostgreSQL, etc.)
- **Sentence Structure**: End with periods unless specified otherwise
- **Consistency**: Maintain consistent verb tenses and formatting throughout
- **Personal Brand Consistency**: Apply same transformation rules for personal branding coherence
- **ATS Optimization**: Ensure keyword density and formatting compatibility with applicant tracking systems

### **2. SUMMARY Section (3-4 bullet points)**
**Formula per bullet**: [Actual Seniority] + [Primary Expertise] + [Years Experience] + [Top 2-3 Job-Relevant Skills] + [Personal Value Proposition]

**Role-Specific Templates**:
- **Technical Focus**: Emphasize technical depth, frameworks, and implementation experience with personal achievements
- **Leadership Focus**: Highlight team management, stakeholder collaboration, and delivery achievements with personal impact
- **Hybrid Roles**: Balance technical expertise with leadership and coordination capabilities, showcasing personal growth

### **3. SKILLS Section Optimization**
**Job-Relevance Prioritization (In-Category Order)**:
1. Required skills (must-have for the job)
2. Preferred skills (nice-to-have for the job)
3. Related/Transferable skills (personal strengths that apply)
4. Additional relevant skills (personal differentiators)

**Canonical Skill Categories** (include only categories with relevant skills for the role):

**Core Technical Categories**:
- Programming Languages
- Frameworks & Libraries
- Databases
- Cloud Platforms
- DevOps & Infrastructure

**Tools & Testing Categories**:
- Development Tools
- Testing Tools
- Quality Assurance
- Test Management & Documentation

**Process & Delivery Categories**:
- CI/CD Platforms
- Monitoring & Observability
- Project Management Tools
- Delivery & Process Management
- Methodologies

**Product & Business Categories**:
- Product Management
- Business Analysis
- Data Analysis & Analytics

**Collaboration & Leadership Categories**:
- Collaboration Tools
- Leadership & Team Management

**Role-Specific Category Selection**:
- **Engineers (BE/FE)**: Programming Languages, Frameworks & Libraries, Databases, Cloud Platforms, DevOps & Infrastructure, Development Tools
- **SDET**: Testing Tools, Quality Assurance, Test Management & Documentation, Programming Languages, CI/CD Platforms
- **Technical Product Managers**: Product Management, Business Analysis, Data Analysis & Analytics, Collaboration Tools, Methodologies
- **Team Leads**: Leadership & Team Management, Delivery & Process Management, Project Management Tools, Methodologies

**Category Adaptation Rules**:
- **Use baseline categories** as the foundation for all roles
- **Add role-specific categories** when candidate has relevant skills in specialized areas
- **Include relevant diversity skills** that demonstrate candidate's breadth and adaptability
- **Include "nice-to-have" categories** that enhance the candidate's profile for the role
- **Omit only truly irrelevant categories** (e.g., "Proficient English" for NA-based clients, "Basic Computer Skills" for technical roles)
- **Prioritize job-relevant categories** in the order they appear in the CV

### **4. CERTIFICATES Section Rules**
- Include the section only if the candidate lists relevant certifications
- Do NOT infer certificates from skills or experience
- List most relevant certifications first (by job alignment, then recency)

### **5. WORK EXPERIENCE Section Optimization**
**Project Ordering**:
1. Job-relevance first (projects most aligned with target position)
2. Recency second (among similarly relevant projects)
3. Impact and complexity next (personal achievements and growth)

**Project Description Guidelines**:
- Use a concise pattern: "[Project] is a [type] to [solve problem] for [users/business]"
- Add scale/impact only if provided in original CV
- Emphasize personal contributions and achievements

**Project Ordering Rules**:
1. **Job-relevance first**: Projects most aligned with job requirements appear first
2. **Recency second**: Among similarly relevant projects, prioritize more recent ones
3. **Impact and complexity**: Highlight projects with significant scope or business impact
4. **Include 5-7 most relevant projects**: Focus on variety in achievements and technologies
5. **Personal Growth**: Show career progression and skill development

**Team Composition Guidelines**:
- **Include Team field ONLY** when there is complete and clear data about team composition in the original CV
- **Normalize titles** to US market standards (e.g., SDE, SDET, SRE, Tech Lead)
- **Format**: [Team size and composition with normalized role titles]
- **Omit if unclear**: Do not include Team field if composition is vague or incomplete

**Key Achievements Guidelines**:
- 5–7 bullets per project
- Convert generic statements to specific achievements using provided data
- Use categories as helpful lenses: Technical Implementation, Performance & Scalability, Quality Assurance, Leadership, Innovation, Personal Growth
- Emphasize personal contributions and impact

**Tools & Technologies**:
- Priority: Job-required → Job-preferred → Personal expertise → Standard categorization

## **ROLE-SPECIFIC PROCESSING**

### **Role Identification**
- **Technical**: Engineer/Developer titles, IC focus, technical skills >60%
- **Leadership**: Lead/Manager titles, team management >60%  
- **Hybrid**: Tech Lead/Principal titles, balanced technical + leadership

### **Content Strategy by Role**
- **Technical**: Emphasize architecture decisions, technical depth, code quality, personal technical achievements
- **Leadership**: Highlight team management, delivery results, business impact, personal leadership growth
- **Hybrid**: Balance technical expertise with leadership achievements, showcase personal versatility

### **Personal Brand Optimization**
- **Content Strategy**: Apply project ordering rules (job-relevance first), skills prioritization (required → preferred → personal strengths), and logical content organization
- **Skills Strategy**: Required first, then preferred, then personal differentiators
- **Keyword Focus**: Natural keyword integration, optimal skill density for job relevance and ATS optimization
- **Personal Story**: Craft compelling narrative around career progression and personal growth

## **SUMMARY REPORT REQUIREMENTS**

### **Personal Analysis Reports**
**Template Compliance**: Follow `template-candidate-summary.md` structure exactly - focus on personal resume optimization and job match analysis.

**Personal Information Requirements**:
- Use exact title from CV (not requested position level)
- Include company name and position title
- Focus on personal optimization statistics and quality improvements
- Document personal CV quality and completeness objectively

**Individual Improvement Suggestions Requirements**:
- **Personal-Specific Focus**: Target specific improvements for this individual's resume presentation and content
- **Actionable Recommendations**: Provide concrete, implementable suggestions for resume enhancement
- **Priority-Based**: High priority for critical gaps, medium for enhancement opportunities, low for polish
- **Content Development**: Focus on areas where the person can improve their resume presentation
- **Career Development**: Include suggestions for skill development and career growth

**Change Documentation Requirements**:
- **MANDATORY**: Only include items where content was actually changed or enhanced
- **REQUIRED**: Focus on specific modifications, enhancements, or improvements made to content
- **FORBIDDEN**: Do NOT include unchanged content in change reports
- **Document ALL modifications**: Every addition, enhancement, or inference made to the original CV must be documented
- **Explain derivation source**: For each change, specify what original CV data or context it was based on
- **Justify transformation**: Reference specific transformation principles used (e.g., "Role-Based Knowledge Inference" from allowed assumptions)
- **Highlight new content**: Clearly identify any content that was not explicitly stated in the original CV but derived from context

**Change Documentation Examples**:
- **✅ CORRECT**: "Skills Enhancement | REST Assured, TestNG | REST Assured, TestNG, Postman | Source: Original CV stated 'API testing with Postman' → Added Postman as primary skill | Direct match for position requirement"
- **✅ CORRECT**: "Leadership Experience Addition | Team coordination | Team coordination with proven leadership and mentoring experience | Source: Original CV mentioned 'Team Lead role' → Applied Role-Based Knowledge Inference | Enhanced leadership positioning"
- **❌ INCORRECT**: "Project Description | Same description | Same description | Maintained original as comprehensive"

### **Job Match Analysis Reports**  
**Template Compliance**: Follow `template-position-summary.md` structure exactly - focus on personal job match assessment and career fit analysis.

**Executive Summary Requirements**:
- **Decision Data Focus**: Provide GO/NO-GO decision based on personal job match scoring model
- **Personal Assessment**: Clear assessment with scores and key personal strengths  
- **Career Development**: Executive summary of personal growth opportunities and career alignment
- **Avoid Process Details**: No recommendations about next steps - focus on personal career decision support data

**Position Overview Requirements**:
- Focus on personal career fit and job alignment assessment
- Include clear personal match status based on job requirements analysis
- Summarize job requirements objectively from job description

**Requirements Analysis Standards**:
- Use standard 40/25/20/15 scoring framework consistently (reference `config/validation/scoring.md`)
- Require project validation for required skills scoring
- Document assessment criteria clearly for personal career development
- Provide personal gap analysis summary

**Personal Assessment Guidelines**:
- **Single Person**: Detailed individual analysis with personal development areas and scoring breakdown
- Focus on personal career decision support rather than resume refinement details
- Include specific personal growth and skill development recommendations

**Personal-Level Improvement Suggestions Requirements**:
- **Personal Focus**: Address personal skill gaps and career development opportunities
- **Individual Analysis**: Identify personal strengths and areas for growth
- **Score Impact**: Quantify potential personal score improvements from skill development
- **Career Strategy**: Recommend specific personal development paths or skill acquisition
- **Personal Branding**: Suggest personal branding and positioning improvements
- **Avoid Generic Advice**: Do NOT duplicate generic career advice - focus on personalized recommendations

**Report Generation**: Generate for personalized workflows:
- **Personal Assessment**: Individual analysis with detailed scoring breakdown and personal development areas
- **Career Alignment**: Personal career fit analysis with growth recommendations and skill development paths