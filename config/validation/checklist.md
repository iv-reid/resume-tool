# Personalized Resume Quality Validation Checklist

> **Purpose**: This checklist ensures that all personalized resumes meet quality standards and comply with formatting, content, and job-specific optimization requirements before final delivery.

## **VALIDATION PROCESS**

**Critical Requirements**:
- [ ] **ALL items in this checklist must be verified and confirmed for each personalized resume**
- [ ] **If ANY discrepancy is found, resolve it by modifying the personalized resume**
- [ ] **Repeat validation until 100% compliance is achieved**
- [ ] **Only proceed to PDF generation and reporting after complete validation**

---

## **1. PERSONAL HEADER VALIDATION**

### **Header Presence and Structure**
- [ ] **Personal header is present** at the top of the resume
- [ ] **Header includes candidate name and target position** clearly displayed
- [ ] **Contact information** is properly formatted and complete

### **Contact Information Accuracy**
- [ ] **Candidate name** matches the source CV exactly (proper capitalization)
- [ ] **Target position title** matches the job description exactly
- [ ] **Email address** is present and properly formatted
- [ ] **Phone number** is present and properly formatted
- [ ] **LinkedIn profile** is included if available
- [ ] **Portfolio/website** is included if available
- [ ] **Location** is included and relevant to job requirements

### **Professional Branding**
- [ ] **Professional title/current role** is clearly stated
- [ ] **Optional professional summary line** enhances personal brand
- [ ] **Header formatting** is clean and professional
- [ ] **Horizontal rule** (`---`) appears after header section

---

## **2. SECTION STRUCTURE AND ORDERING**

### **Required Section Sequence**
- [ ] **Section 1**: SUMMARY (## SUMMARY)
- [ ] **Section 2**: SKILLS (## SKILLS)
- [ ] **Section 3**: CERTIFICATES (## CERTIFICATES) - **ONLY if present in source CV**
- [ ] **Section 4**: WORK EXPERIENCE (## WORK EXPERIENCE)
- [ ] **No additional sections** beyond the above

### **Page Break Requirements**
- [ ] **SKILLS section** starts on a new page (page break before `## SKILLS`)
- [ ] **WORK EXPERIENCE section** starts on a new page (page break before `## WORK EXPERIENCE`)
- [ ] **Page breaks** are implemented using `<div style="page-break-before: always;"></div>`

---

## **3. SUMMARY SECTION VALIDATION**

### **Format Requirements**
- [ ] **Bullet list format** (using `-` bullets)
- [ ] **3-4 bullet points** total (no more, no less)
- [ ] **Complete sentences** for each bullet point
- [ ] **All bullets end with periods** (mandatory punctuation)

### **Content Requirements**
- [ ] **First bullet**: Seniority + primary expertise + years of experience + specific domain
- [ ] **Second bullet**: Proven expertise in top job-relevant skills with focus on key area
- [ ] **Third bullet**: Quantified achievement with scale/impact metrics (if available in source)
- [ ] **Fourth bullet**: Unique personal value proposition highlighting collaboration/performance optimization
- [ ] **Job-specific optimization**: Summary aligns with job requirements and company culture
- [ ] **Personal branding**: Consistent personal brand messaging throughout

---

## **4. SKILLS SECTION VALIDATION**

### **Format Requirements**
- [ ] **Bullet list format** for all skill categories
- [ ] **Category format**: `- **[Category Name]**: [Skill 1], [Skill 2], [Skill 3]` (no hyphens in skill lists)
- [ ] **Bold category names** using `**Category Name**` format
- [ ] **Comma-separated skills** within each category
- [ ] **No trailing periods** on skill category lines
- [ ] **Job relevance note** explaining skill prioritization

### **Content Requirements**
- [ ] **Only includes categories with relevant skills** (empty categories omitted)
- [ ] **Job-relevant skills prioritized** within each category (required → preferred → transferable → personal differentiators)
- [ ] **Canonical category names** from `instructions.md` are used
- [ ] **Proper skill naming** (correct capitalization: Git, JavaScript, MongoDB, etc.)
- [ ] **NO duplicate skills across different categories** - each skill appears in only one category to avoid redundancy
- [ ] **ATS optimization**: Skills include keywords from job description

### **Category Ordering**
- [ ] **Core Languages** (if applicable)
- [ ] **Testing Tools** (if applicable)
- [ ] **Quality Assurance** (if applicable)
- [ ] **CI/CD Platforms** (if applicable)
- [ ] **Cloud Platforms** (if applicable)
- [ ] **Development Tools** (if applicable)
- [ ] **Databases** (if applicable)
- [ ] **DevOps & Infrastructure** (if applicable)
- [ ] **Monitoring & Observability** (if applicable)
- [ ] **Collaboration Tools** (if applicable)
- [ ] **Methodologies** (if applicable)
- [ ] **Leadership** (if applicable)

---

## **5. CERTIFICATES SECTION VALIDATION**

### **Inclusion Rules**
- [ ] **Section included ONLY if** candidate has relevant certifications in source CV
- [ ] **Section completely omitted** if no certifications in source CV
- [ ] **NO fabricated certificates** - only those explicitly mentioned in source

### **Format Requirements (if section exists)**
- [ ] **Bullet list format** using `-` bullets
- [ ] **Format**: `- **[Certificate Name]** - [Issuing Organization] ([Year])`
- [ ] **Bold certificate names** using `**Certificate Name**` format
- [ ] **Most relevant certificates listed first** (job alignment priority)

---

## **6. WORK EXPERIENCE SECTION VALIDATION**

### **Section Header**
- [ ] **Horizontal rule** (`---`) appears after "## WORK EXPERIENCE" header
- [ ] **Project entries** follow standard structure consistently

### **Project Entry Structure**
Each project must have the following structure in exact order:

#### **Project Header**
- [ ] **Format**: `### [Month Year] - [Month Year]: [Company Name] ([Optional: Website Link])`
- [ ] **Date format**: Month names spelled out (January, February, etc.)
- [ ] **Company name** matches source CV
- [ ] **Website link** only if provided in source CV

#### **Required Fields (in order)**
- [ ] **Client**: `**Client**: [Client Name] ([Industry/Domain])`
- [ ] **Project**: `**Project**: [Description ending with a period, emphasizing personal contributions.]`
- [ ] **Team**: `**Team**: [Team composition]` - **ONLY if clear team data available in source CV**
- [ ] **Role(s)**: `**Role(s)**: [Candidate's specific role(s)]`
- [ ] **Key Achievements**: (see detailed requirements below)
- [ ] **Tools and Technologies**: `**Tools and Technologies**: [comma-separated list]`

#### **Project Field Formatting**
- [ ] **Client field**: Industry/domain in parentheses
- [ ] **Project description**: MUST end with a period and emphasize personal contributions
- [ ] **Team field**: Include ONLY when complete team data available; omit if unclear
- [ ] **Role(s) field**: Use exact role titles from source CV
- [ ] **Tools and Technologies**: Single line, comma-separated, NO period at end

### **Key Achievements Validation**
- [ ] **Empty line** after "**Key Achievements**:" before first bullet
- [ ] **5-7 bullet points** per project (no more, no less)
- [ ] **All bullets end with periods** (mandatory punctuation)
- [ ] **Quantified achievements** where data available in source CV
- [ ] **No fabricated metrics** - only use provided or logically inferred data
- [ ] **Varied achievement types**: Technical, performance, leadership, innovation, quality, personal growth
- [ ] **Personal impact emphasis**: Achievements highlight personal contributions and impact
- [ ] **Job relevance**: Achievements align with job requirements and demonstrate relevant skills

### **Project Separation**
- [ ] **Horizontal rule** (`---`) between each project entry
- [ ] **NO horizontal rule or line break** after the final project entry
- [ ] **Consistent spacing** between all project sections

---

## **7. CONTENT QUALITY VALIDATION**

### **Language and Grammar**
- [ ] **Professional tone** throughout the document
- [ ] **Correct spelling** for all technical terms and proper nouns
- [ ] **Consistent verb tenses** (past tense for completed work)
- [ ] **Complete sentences** where required (summary, achievements)

### **Technical Accuracy**
- [ ] **Technology names** use correct capitalization (Git, JavaScript, MongoDB, JWT, PostgreSQL, etc.)
- [ ] **Framework/library names** are properly formatted
- [ ] **Role titles** are normalized to US market standards where appropriate (SDE, SDET, TPM, etc.)

### **Content Authenticity**
- [ ] **No fabricated information** - all content derived from source CV
- [ ] **Logical inferences** follow allowed assumption guidelines
- [ ] **Quantified data** only when provided in source or highly predictable from context
- [ ] **Skills and experience** match source CV capabilities

---

## **8. JOB-SPECIFIC OPTIMIZATION VALIDATION**

### **Job Match Alignment**
- [ ] **Required skills** are prominently featured and validated in projects
- [ ] **Preferred skills** are included where available
- [ ] **Transferable skills** are highlighted appropriately
- [ ] **Personal differentiators** are emphasized

### **Keyword Optimization**
- [ ] **Job description keywords** are naturally integrated throughout resume
- [ ] **ATS-friendly formatting** is maintained
- [ ] **Keyword density** is optimal (not over-stuffed)
- [ ] **Natural language flow** is preserved

### **Cultural Fit Indicators**
- [ ] **Company values alignment** is demonstrated through achievements
- [ ] **Work style indicators** match job requirements
- [ ] **Team collaboration** examples are included where relevant
- [ ] **Personal growth** and learning examples are highlighted

---

## **9. FORMATTING CONSISTENCY VALIDATION**

### **Markdown Formatting**
- [ ] **Section headers** use `##` format (H2)
- [ ] **Project headers** use `###` format (H3)
- [ ] **Bold text** uses `**text**` format consistently
- [ ] **Bullet lists** use `-` character consistently
- [ ] **HTML elements** (page breaks, header) are properly formatted

### **Professional Presentation**
- [ ] **Consistent spacing** between sections
- [ ] **Proper indentation** for sub-elements
- [ ] **Clean formatting** with no extra line breaks or spaces
- [ ] **Readable structure** with clear visual hierarchy

---

## **10. FILE NAMING VALIDATION**

### **Output File Names**
- [ ] **MD file**: `[First Name] [Last Name] - [Target Position].md`
- [ ] **PDF file**: `[First Name] [Last Name] - [Target Position].pdf`

### **File Location**
- [ ] **Source files** remain unmodified in `workspace/input/` folder
- [ ] **Working files** remain in `workspace/temp/` folder
- [ ] **Personalized resumes** are in `workspace/output/` folder

---

## **11. FINAL QUALITY CHECKS**

### **Completeness**
- [ ] **All required sections** are present and properly formatted
- [ ] **All projects** follow identical structural patterns
- [ ] **All achievements** are properly documented and formatted
- [ ] **All skills** are categorized and prioritized correctly

### **Compliance**
- [ ] **Template compliance**: Follows `template-cv.md` structure exactly
- [ ] **Formatting compliance**: Meets all `formatting.md` requirements
- [ ] **Content compliance**: Follows all `instructions.md` transformation rules
- [ ] **Workflow compliance**: Meets all `workflow.md` standards

### **Professional Standards**
- [ ] **Document reads professionally** from start to finish
- [ ] **Information flows logically** between sections
- [ ] **Candidate is presented optimally** for job requirements
- [ ] **Personal branding** is consistent and professional

---

## **VALIDATION COMPLETION**

**Before proceeding to Phase 5 (Finalization)**:
- [ ] **ALL checklist items verified** for each personalized resume
- [ ] **All discrepancies resolved** through resume modifications
- [ ] **Final quality review completed** by reading entire resume
- [ ] **Ready for PDF generation** and summary reporting

**Note**: This validation must be completed for each personalized resume before any PDF generation or summary report creation begins.

---

## **2. SECTION STRUCTURE AND ORDERING**

### **Required Section Sequence**
- [ ] **Section 1**: SUMMARY (## SUMMARY)
- [ ] **Section 2**: SKILLS (## SKILLS)
- [ ] **Section 3**: CERTIFICATES (## CERTIFICATES) - **ONLY if present in source CV**
- [ ] **Section 4**: WORK EXPERIENCE (## WORK EXPERIENCE)
- [ ] **No additional sections** beyond the above

### **Page Break Requirements**
- [ ] **SKILLS section** starts on a new page (page break before `## SKILLS`)
- [ ] **WORK EXPERIENCE section** starts on a new page (page break before `## WORK EXPERIENCE`)
- [ ] **Page breaks** are implemented using `<div style="page-break-before: always;"></div>`

---

## **3. SUMMARY SECTION VALIDATION**

### **Format Requirements**
- [ ] **Bullet list format** (using `-` bullets)
- [ ] **3-4 bullet points** total (no more, no less)
- [ ] **Complete sentences** for each bullet point
- [ ] **All bullets end with periods** (mandatory punctuation)

### **Content Requirements**
- [ ] **First bullet**: Seniority + primary expertise + years of experience + specific domain
- [ ] **Second bullet**: Proven expertise in top job-relevant skills with focus on key area
- [ ] **Third bullet**: Quantified achievement with scale/impact metrics (if available in source)
- [ ] **Fourth bullet**: Unique value proposition highlighting collaboration/performance optimization

---

## **4. SKILLS SECTION VALIDATION**

### **Format Requirements**
- [ ] **Bullet list format** for all skill categories
- [ ] **Category format**: `- **[Category Name]**: [Skill 1], [Skill 2], [Skill 3]` (no hyphens in skill lists)
- [ ] **Bold category names** using `**Category Name**` format
- [ ] **Comma-separated skills** within each category
- [ ] **No trailing periods** on skill category lines

### **Content Requirements**
- [ ] **Only includes categories with relevant skills** (empty categories omitted)
- [ ] **Job-relevant skills prioritized** within each category (required → preferred → related)
- [ ] **Canonical category names** from `instructions.md` are used
- [ ] **Proper skill naming** (correct capitalization: Git, JavaScript, MongoDB, etc.)
- [ ] **NO duplicate skills across different categories** - each skill appears in only one category to avoid redundancy

### **Category Ordering**
- [ ] **Core Languages** (if applicable)
- [ ] **Testing Tools** (if applicable)
- [ ] **Quality Assurance** (if applicable)
- [ ] **CI/CD Platforms** (if applicable)
- [ ] **Cloud Platforms** (if applicable)
- [ ] **Development Tools** (if applicable)
- [ ] **Databases** (if applicable)
- [ ] **DevOps & Infrastructure** (if applicable)
- [ ] **Monitoring & Observability** (if applicable)
- [ ] **Collaboration Tools** (if applicable)
- [ ] **Methodologies** (if applicable)
- [ ] **Leadership** (if applicable)

---

## **5. CERTIFICATES SECTION VALIDATION**

### **Inclusion Rules**
- [ ] **Section included ONLY if** candidate has relevant certifications in source CV
- [ ] **Section completely omitted** if no certifications in source CV
- [ ] **NO fabricated certificates** - only those explicitly mentioned in source

### **Format Requirements (if section exists)**
- [ ] **Bullet list format** using `-` bullets
- [ ] **Format**: `- **[Certificate Name]** - [Issuing Organization] ([Year])`
- [ ] **Bold certificate names** using `**Certificate Name**` format
- [ ] **Most relevant certificates listed first** (job alignment priority)

---

## **6. WORK EXPERIENCE SECTION VALIDATION**

### **Section Header**
- [ ] **Horizontal rule** (`---`) appears after "## WORK EXPERIENCE" header
- [ ] **Project entries** follow standard structure consistently

### **Project Entry Structure**
Each project must have the following structure in exact order:

#### **Project Header**
- [ ] **Format**: `### [Month Year] - [Month Year]: [Company Name] ([Optional: Website Link])`
- [ ] **Date format**: Month names spelled out (January, February, etc.)
- [ ] **Company name** matches source CV
- [ ] **Website link** only if provided in source CV

#### **Required Fields (in order)**
- [ ] **Client**: `**Client**: [Client Name] ([Industry/Domain])`
- [ ] **Project**: `**Project**: [Description ending with a period.]`
- [ ] **Team**: `**Team**: [Team composition]` - **ONLY if clear team data available in source CV**
- [ ] **Role(s)**: `**Role(s)**: [Candidate's specific role(s)]`
- [ ] **Key Achievements**: (see detailed requirements below)
- [ ] **Tools and Technologies**: `**Tools and Technologies**: [comma-separated list]`

#### **Project Field Formatting**
- [ ] **Client field**: Industry/domain in parentheses
- [ ] **Project description**: MUST end with a period
- [ ] **Team field**: Include ONLY when complete team data available; omit if unclear
- [ ] **Role(s) field**: Use exact role titles from source CV
- [ ] **Tools and Technologies**: Single line, comma-separated, NO period at end

### **Key Achievements Validation**
- [ ] **Empty line** after "**Key Achievements**:" before first bullet
- [ ] **5-7 bullet points** per project (no more, no less)
- [ ] **All bullets end with periods** (mandatory punctuation)
- [ ] **Quantified achievements** where data available in source CV
- [ ] **No fabricated metrics** - only use provided or logically inferred data
- [ ] **Varied achievement types**: Technical, performance, leadership, innovation, quality

### **Project Separation**
- [ ] **Horizontal rule** (`---`) between each project entry
- [ ] **NO horizontal rule or line break** after the final project entry
- [ ] **Consistent spacing** between all project sections

---

## **7. CONTENT QUALITY VALIDATION**

### **Language and Grammar**
- [ ] **Professional tone** throughout the document
- [ ] **Correct spelling** for all technical terms and proper nouns
- [ ] **Consistent verb tenses** (past tense for completed work)
- [ ] **Complete sentences** where required (summary, achievements)

### **Technical Accuracy**
- [ ] **Technology names** use correct capitalization (Git, JavaScript, MongoDB, JWT, PostgreSQL, etc.)
- [ ] **Framework/library names** are properly formatted
- [ ] **Role titles** are normalized to US market standards where appropriate (SDE, SDET, TPM, etc.)

### **Content Authenticity**
- [ ] **No fabricated information** - all content derived from source CV
- [ ] **Logical inferences** follow allowed assumption guidelines
- [ ] **Quantified data** only when provided in source or highly predictable from context
- [ ] **Skills and experience** match source CV capabilities

---

## **8. FORMATTING CONSISTENCY VALIDATION**

### **Markdown Formatting**
- [ ] **Section headers** use `##` format (H2)
- [ ] **Project headers** use `###` format (H3)
- [ ] **Bold text** uses `**text**` format consistently
- [ ] **Bullet lists** use `-` character consistently
- [ ] **HTML elements** (page breaks, header) are properly formatted

### **Professional Presentation**
- [ ] **Consistent spacing** between sections
- [ ] **Proper indentation** for sub-elements
- [ ] **Clean formatting** with no extra line breaks or spaces
- [ ] **Readable structure** with clear visual hierarchy

---

## **9. FILE NAMING VALIDATION**

### **Output File Names**
- [ ] **MD file**: `[First Name] [Last Name] - [Actual Seniority Level].md`
- [ ] **PDF file**: `[First Name] [Last Name] - [Actual Seniority Level].pdf`

### **File Location**
- [ ] **Source files** remain unmodified in `workspace/input/` folder
- [ ] **Working files** remain in `workspace/temp/` folder
- [ ] **Refined CVs** are in `workspace/output/` folder

---

## **10. FINAL QUALITY CHECKS**

### **Completeness**
- [ ] **All required sections** are present and properly formatted
- [ ] **All projects** follow identical structural patterns
- [ ] **All achievements** are properly documented and formatted
- [ ] **All skills** are categorized and prioritized correctly

### **Compliance**
- [ ] **Template compliance**: Follows `template-cv.md` structure exactly
- [ ] **Formatting compliance**: Meets all `formatting.md` requirements
- [ ] **Content compliance**: Follows all `instructions.md` transformation rules
- [ ] **Workflow compliance**: Meets all `workflow.md` standards

### **Professional Standards**
- [ ] **Document reads professionally** from start to finish
- [ ] **Information flows logically** between sections
- [ ] **Candidate is presented optimally** for job requirements
- [ ] **ivai branding** is consistent and professional

---

## **VALIDATION COMPLETION**

**Before proceeding to Phase 5 (Finalization)**:
- [ ] **ALL checklist items verified** for each CV
- [ ] **All discrepancies resolved** through CV modifications
- [ ] **Final quality review completed** by reading entire CV
- [ ] **Ready for PDF generation** and summary reporting

**Note**: This validation must be completed for each individual CV before any PDF generation or summary report creation begins.