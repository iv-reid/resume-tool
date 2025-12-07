#!/usr/bin/env python3
"""
TXT to Markdown Converter for Job Descriptions
Converts plain text job descriptions to Markdown format while preserving content and improving structure.
"""

import os
import sys
import re
from pathlib import Path

def detect_section_headers(line):
    """Detect if a line is likely a section header."""
    line = line.strip()
    
    # Common section headers in job descriptions
    header_patterns = [
        r'^(summary|overview|description|about|job\s+summary|role\s+summary)',
        r'^(job\s+duties|essential\s+functions|responsibilities|duties|key\s+responsibilities)',
        r'^(qualifications|requirements|required\s+qualifications|minimum\s+qualifications)',
        r'^(preferred\s+qualifications|preferred\s+requirements|nice\s+to\s+have)',
        r'^(skills|required\s+skills|technical\s+skills|core\s+skills)',
        r'^(experience|required\s+experience|work\s+experience)',
        r'^(education|educational\s+requirements|degree\s+requirements)',
        r'^(benefits|compensation|salary|perks)',
        r'^(about\s+(us|the\s+company|our\s+company)|company\s+(overview|description))',
        r'^(application|how\s+to\s+apply|apply)',
        r'^(equal\s+opportunity|diversity|inclusion)',
    ]
    
    for pattern in header_patterns:
        if re.match(pattern, line, re.IGNORECASE):
            return True
    
    # Check if line is all caps (common for headers)
    if len(line) > 2 and line.isupper() and not line.endswith('.'):
        return True
    
    # Check if line ends with colon (header indicator)
    if line.endswith(':') and len(line.split()) <= 5:
        return True
    
    return False

def is_bullet_point(line):
    """Check if line is a bullet point."""
    line = line.strip()
    bullet_patterns = [
        r'^[•\-\*\+]\s+',  # Bullet symbols
        r'^\d+\.\s+',      # Numbered list
        r'^[a-zA-Z]\.\s+', # Lettered list
        r'^[ivxIVX]+\.\s+' # Roman numerals
    ]
    
    for pattern in bullet_patterns:
        if re.match(pattern, line):
            return True
    
    return False

def format_line(line, prev_line="", next_line=""):
    """Format a single line based on context."""
    line = line.strip()
    
    if not line:
        return ""
    
    # Check if it's a section header
    if detect_section_headers(line):
        # Remove trailing colon if present
        header_text = line.rstrip(':')
        return f"## {header_text.title()}"
    
    # Check if it's a bullet point
    if is_bullet_point(line):
        # Clean up bullet formatting
        clean_line = re.sub(r'^[•\-\*\+]\s*', '- ', line)
        clean_line = re.sub(r'^\d+\.\s*', '- ', clean_line)
        clean_line = re.sub(r'^[a-zA-Z]\.\s*', '- ', clean_line)
        clean_line = re.sub(r'^[ivxIVX]+\.\s*', '- ', clean_line)
        return clean_line
    
    # Check if it's likely a standalone title/company name (first few lines)
    if len(line.split()) <= 10 and (line.isupper() or line.istitle()):
        # Could be job title or company name
        return f"# {line}"
    
    # Regular paragraph
    return line

def convert_txt_to_markdown(txt_path, md_path):
    """Convert TXT file to Markdown format."""
    try:
        print(f"📄 Reading TXT file: {txt_path}")
        
        with open(txt_path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
        
        markdown_lines = []
        first_section = True
        
        for i, line in enumerate(lines):
            line = line.strip()
            
            if not line:
                # Preserve empty lines for spacing
                markdown_lines.append("")
                continue
            
            # Get context lines
            prev_line = lines[i-1].strip() if i > 0 else ""
            next_line = lines[i+1].strip() if i < len(lines)-1 else ""
            
            # Special handling for first significant line (likely job title/company)
            if first_section and len(line.split()) <= 15:
                if any(keyword in line.lower() for keyword in ['position', 'role', 'job', 'engineer', 'manager', 'developer', 'analyst']):
                    markdown_lines.append(f"# {line}")
                    first_section = False
                    continue
                elif any(keyword in line.lower() for keyword in ['company', 'corp', 'inc', 'ltd', 'llc', 'systems', 'technologies']):
                    markdown_lines.append(f"**Company**: {line}")
                    first_section = False
                    continue
            
            # Format the line
            formatted_line = format_line(line, prev_line, next_line)
            markdown_lines.append(formatted_line)
            
            if first_section and formatted_line:
                first_section = False
        
        # Clean up multiple empty lines
        cleaned_lines = []
        prev_empty = False
        
        for line in markdown_lines:
            if line.strip() == "":
                if not prev_empty:
                    cleaned_lines.append("")
                prev_empty = True
            else:
                cleaned_lines.append(line)
                prev_empty = False
        
        # Write to markdown file
        print(f"📝 Writing Markdown file: {md_path}")
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(cleaned_lines))
        
        print(f"✅ Successfully converted TXT to Markdown")
        return True
        
    except Exception as e:
        print(f"❌ Error converting TXT to Markdown: {e}")
        return False

def main():
    """Main conversion function."""
    if len(sys.argv) != 3:
        print("Usage: python3 convert_txt_to_md.py <input_txt_file> <output_md_file>")
        print("\nExample:")
        print("  python3 tools/scripts/convert_txt_to_md.py 'workspace/input/Job Description.txt' 'workspace/temp/job_description.md'")
        sys.exit(1)
    
    txt_path = sys.argv[1]
    md_path = sys.argv[2]
    
    # Validate input file exists
    if not os.path.exists(txt_path):
        print(f"❌ Error: Input file '{txt_path}' not found")
        sys.exit(1)
    
    # Validate input file extension
    if not txt_path.lower().endswith('.txt'):
        print(f"❌ Error: Input file must have .txt extension")
        sys.exit(1)
    
    # Ensure output directory exists
    output_dir = os.path.dirname(md_path)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    print(f"🚀 Starting TXT to Markdown conversion...")
    print(f"📂 Input:  {txt_path}")
    print(f"📂 Output: {md_path}")
    
    success = convert_txt_to_markdown(txt_path, md_path)
    
    if success:
        print(f"✅ Conversion completed successfully!")
        print(f"📄 Markdown saved to: {md_path}")
        
        # Show file size for verification
        if os.path.exists(md_path):
            size = os.path.getsize(md_path)
            print(f"📊 Output file size: {size} bytes")
    else:
        print(f"❌ Conversion failed. Please check input file and try again.")
        sys.exit(1)

if __name__ == "__main__":
    main()