# CV Formatting Standards

> **Purpose**: This document defines the formatting requirements for CV generation, ensuring consistent professional presentation across all ivai client deliverables.

## **ivai CORPORATE HEADER**

Header HTML structure is defined in `template-cv.md`. Apply the styling rules below.

### **Header Styling Requirements**
- **Logo**: ivai logo on left side
- **Contact Info**: Right-aligned company information
- **Text-based**: HTML structure for reliable rendering
- **Professional**: Clean, corporate presentation
- **Consistent**: Same header on all CVs

### **Candidate Name Formatting**
- **Bold Text**: Use `**text**` format, NOT H1 header
- **Dash Separator**: Use en-dash (–) between name and title
- **No Extra Spacing**: Directly after header

## **SUMMARY SECTION FORMATTING**

### **Typographic Requirements**
- **Complete Sentences**: Each bullet must be a full sentence
- **Periods**: All bullets must end with periods

## **SKILLS SECTION FORMATTING**

### **Presentation Guidance**
- **Bullet List**: Use bullet points for each skill category
- **Category Format**: Each bullet should be formatted as "Group Name: List of skills" (no hyphens)
- **Omit Empty**: Skip categories with no relevant skills
- **No Trailing Periods**: Do not end individual skill/category lines with periods

## **CERTIFICATES SECTION**
Structural details are defined in `template-cv.md`. Apply consistent typography when present.

## **WORK EXPERIENCE FORMATTING**

Structural elements (project sub-sections, ordering, and fields) are defined in `template-cv.md`.

### **Achievement Bullet Requirements**
- **CRITICAL**: Empty line after "**Key Achievements**:" before first bullet
- **Periods**: ALL achievement bullets MUST end with periods
 
### **Section and Field Punctuation**
- **Project Description**: The "Project" field description line MUST end with a period.
- **Tools and Technologies**: Single line, comma-separated, MUST NOT end with a period.

### **Project Separation and Spacing**
- **Between Projects**: Use horizontal rule (`---`) to separate each project entry
- **Last Project**: **NO** horizontal rule or extra line break after the final project entry
 
## **PDF GENERATION FORMATTING**

### **CSS Styling Requirements**
```css
/* ivai Color Scheme */
.ivai-header-text {
    color: #1e72be;
}

/* Standard Fonts */
body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, "Helvetica Neue", Helvetica, sans-serif;
}

/* Skill Category Labels */
strong {
    color: #2c3e50;
}

/* Bullet Points */
ul li {
    color: #2c3e50;
}

/* No Green/Red Colors */
/* Professional styling only */
```

### **Spacing Requirements**
- **Bullet Lists**: Proper spacing for readability
- **Section Breaks**: Clear separation between sections
- **Page Breaks**: Insert an explicit page break before `## SKILLS` and `## WORK EXPERIENCE` sections
- **Margins**: Professional margins for print quality