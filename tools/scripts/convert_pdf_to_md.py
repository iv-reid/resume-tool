#!/usr/bin/env python3
"""
PDF to Markdown Converter for CV and Job Description Files
Extracts text from PDF files and converts to Markdown format while preserving structure and content.
"""

import os
import sys
import subprocess
import re
from pathlib import Path

def install_dependencies():
    """Install required PDF processing dependencies if not present."""
    dependencies = [
        ('PyPDF2', 'PyPDF2'),
        ('pdfplumber', 'pdfplumber'),
    ]
    
    for import_name, install_name in dependencies:
        try:
            __import__(import_name)
            print(f"✅ {install_name} is available")
        except ImportError:
            print(f"📦 Installing {install_name}...")
            try:
                subprocess.run([sys.executable, '-m', 'pip', 'install', install_name], 
                             check=True, capture_output=True)
                print(f"✅ {install_name} installed successfully")
            except subprocess.CalledProcessError as e:
                print(f"❌ Failed to install {install_name}: {e}")
                print(f"Please install manually: pip install {install_name}")
                return False
    return True

def extract_text_with_pdfplumber(pdf_path):
    """Extract text using pdfplumber (preferred method)."""
    try:
        import pdfplumber
        
        text_content = []
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                print(f"📄 Processing page {page_num}/{len(pdf.pages)}")
                page_text = page.extract_text()
                if page_text:
                    text_content.append(page_text)
        
        return '\n'.join(text_content)
    except Exception as e:
        print(f"❌ pdfplumber extraction failed: {e}")
        return None

def extract_text_with_pypdf2(pdf_path):
    """Fallback text extraction using PyPDF2."""
    try:
        import PyPDF2
        
        text_content = []
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            total_pages = len(pdf_reader.pages)
            
            for page_num, page in enumerate(pdf_reader.pages, 1):
                print(f"📄 Processing page {page_num}/{total_pages}")
                page_text = page.extract_text()
                if page_text:
                    text_content.append(page_text)
        
        return '\n'.join(text_content)
    except Exception as e:
        print(f"❌ PyPDF2 extraction failed: {e}")
        return None

def extract_text_with_pdftotext(pdf_path):
    """Fallback using system pdftotext command."""
    try:
        print("🔄 Trying pdftotext command...")
        result = subprocess.run(['pdftotext', pdf_path, '-'], 
                               capture_output=True, text=True, check=True)
        return result.stdout
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"❌ pdftotext extraction failed: {e}")
        return None

def clean_extracted_text(text):
    """Clean and normalize extracted PDF text."""
    if not text:
        return ""
    
    # Split into lines and clean each line
    lines = text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        # Remove excessive whitespace
        line = re.sub(r'\s+', ' ', line.strip())
        
        # Skip very short lines that are likely noise
        if len(line) < 2:
            continue
            
        # Skip lines that are mostly special characters
        if re.match(r'^[^\w\s]*$', line):
            continue
            
        cleaned_lines.append(line)
    
    return '\n'.join(cleaned_lines)

def detect_content_type(text):
    """Detect if the content is a job description or CV."""
    text_lower = text.lower()
    
    # Job description indicators
    jd_keywords = [
        'job description', 'position description', 'job duties', 
        'responsibilities', 'qualifications', 'requirements',
        'we are seeking', 'the ideal candidate', 'looking for'
    ]
    
    # CV indicators
    cv_keywords = [
        'experience', 'education', 'skills', 'work history',
        'employment', 'projects', 'achievements', 'summary',
        'objective', 'profile'
    ]
    
    jd_score = sum(1 for keyword in jd_keywords if keyword in text_lower)
    cv_score = sum(1 for keyword in cv_keywords if keyword in text_lower)
    
    if jd_score > cv_score:
        return 'job_description'
    else:
        return 'cv'

def apply_intelligent_formatting(text, content_type):
    """Apply intelligent formatting similar to TXT converter."""
    lines = text.split('\n')
    formatted_lines = []
    
    for i, line in enumerate(lines):
        line = line.strip()
        if not line:
            continue
        
        # Get context
        prev_line = lines[i-1].strip() if i > 0 else ""
        next_line = lines[i+1].strip() if i < len(lines)-1 else ""
        
        # Apply formatting based on content type
        if content_type == 'job_description':
            formatted_line = format_job_description_line(line, prev_line, next_line)
        else:
            formatted_line = format_cv_line(line, prev_line, next_line)
        
        if formatted_line:
            formatted_lines.append(formatted_line)
    
    # Clean up multiple empty lines
    cleaned_lines = []
    prev_empty = False
    
    for line in formatted_lines:
        if line.strip() == "":
            if not prev_empty:
                cleaned_lines.append("")
            prev_empty = True
        else:
            cleaned_lines.append(line)
            prev_empty = False
    
    return '\n'.join(cleaned_lines)

def format_job_description_line(line, prev_line="", next_line=""):
    """Format job description content."""
    # Common section headers in job descriptions
    header_patterns = [
        r'^(summary|overview|description|about|job\s+summary)',
        r'^(job\s+duties|essential\s+functions|responsibilities|duties)',
        r'^(qualifications|requirements|required\s+qualifications)',
        r'^(preferred\s+qualifications|preferred\s+requirements)',
        r'^(skills|required\s+skills|technical\s+skills)',
        r'^(experience|required\s+experience|work\s+experience)',
        r'^(education|educational\s+requirements)',
        r'^(benefits|compensation|salary)',
        r'^(about\s+(us|the\s+company)|company\s+(overview|description))',
    ]
    
    for pattern in header_patterns:
        if re.match(pattern, line, re.IGNORECASE):
            header_text = line.rstrip(':')
            return f"## {header_text.title()}"
    
    # Check if it's a bullet point
    if re.match(r'^[•\-\*\+]\s+', line) or re.match(r'^\d+\.\s+', line):
        clean_line = re.sub(r'^[•\-\*\+]\s*', '- ', line)
        clean_line = re.sub(r'^\d+\.\s*', '- ', clean_line)
        return clean_line
    
    # Check for all caps headers
    if len(line) > 2 and line.isupper() and not line.endswith('.'):
        return f"## {line.title()}"
    
    # Regular text
    return line

def format_cv_line(line, prev_line="", next_line=""):
    """Format CV content."""
    # Detect section headers
    cv_sections = [
        r'^(summary|profile|objective|overview)',
        r'^(experience|work\s+experience|employment|career)',
        r'^(education|academic|qualifications)',
        r'^(skills|technical\s+skills|core\s+skills)',
        r'^(projects|key\s+projects|notable\s+projects)',
        r'^(achievements|accomplishments|awards)',
        r'^(certifications|certificates|training)',
        r'^(languages|language\s+skills)',
        r'^(interests|hobbies|activities)',
    ]
    
    for pattern in cv_sections:
        if re.match(pattern, line, re.IGNORECASE):
            header_text = line.rstrip(':')
            return f"## {header_text.title()}"
    
    # Company/Job title patterns
    if re.search(r'\d{4}\s*-\s*\d{4}', line) or re.search(r'\d{4}\s*-\s*present', line, re.IGNORECASE):
        return f"### {line}"
    
    # Bullet points
    if re.match(r'^[•\-\*\+]\s+', line) or re.match(r'^\d+\.\s+', line):
        clean_line = re.sub(r'^[•\-\*\+]\s*', '- ', line)
        clean_line = re.sub(r'^\d+\.\s*', '- ', clean_line)
        return clean_line
    
    # Bold text for labels (Name:, Email:, etc.)
    if re.match(r'^[A-Za-z\s]+:\s*', line):
        parts = line.split(':', 1)
        if len(parts) == 2:
            return f"**{parts[0].strip()}**: {parts[1].strip()}"
    
    return line

def convert_pdf_to_markdown(pdf_path, md_path):
    """Convert PDF file to Markdown format."""
    try:
        print(f"📄 Reading PDF file: {pdf_path}")
        
        # Try multiple extraction methods
        extracted_text = None
        
        # Method 1: pdfplumber (best for complex layouts)
        extracted_text = extract_text_with_pdfplumber(pdf_path)
        
        # Method 2: PyPDF2 (fallback)
        if not extracted_text:
            print("🔄 Trying PyPDF2 as fallback...")
            extracted_text = extract_text_with_pypdf2(pdf_path)
        
        # Method 3: pdftotext command (system fallback)
        if not extracted_text:
            print("🔄 Trying pdftotext command as fallback...")
            extracted_text = extract_text_with_pdftotext(pdf_path)
        
        if not extracted_text:
            print("❌ Failed to extract text from PDF using all methods")
            return False
        
        print(f"✅ Successfully extracted {len(extracted_text)} characters")
        
        # Clean the extracted text
        cleaned_text = clean_extracted_text(extracted_text)
        
        if not cleaned_text:
            print("❌ No meaningful text could be extracted from PDF")
            return False
        
        # Detect content type and apply appropriate formatting
        content_type = detect_content_type(cleaned_text)
        print(f"📊 Detected content type: {content_type}")
        
        formatted_text = apply_intelligent_formatting(cleaned_text, content_type)
        
        # Write to markdown file
        print(f"📝 Writing Markdown file: {md_path}")
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(formatted_text)
        
        print(f"✅ Successfully converted PDF to Markdown")
        return True
        
    except Exception as e:
        print(f"❌ Error converting PDF to Markdown: {e}")
        return False

def main():
    """Main conversion function."""
    if len(sys.argv) != 3:
        print("Usage: python3 convert_pdf_to_md.py <input_pdf_file> <output_md_file>")
        print("\nExample:")
        print("  python3 tools/scripts/convert_pdf_to_md.py 'workspace/input/candidate_resume.pdf' 'workspace/temp/candidate_resume.md'")
        print("  python3 tools/scripts/convert_pdf_to_md.py 'workspace/input/job_description.pdf' 'workspace/temp/job_description.md'")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    md_path = sys.argv[2]
    
    # Validate input file exists
    if not os.path.exists(pdf_path):
        print(f"❌ Error: Input file '{pdf_path}' not found")
        sys.exit(1)
    
    # Validate input file extension
    if not pdf_path.lower().endswith('.pdf'):
        print(f"❌ Error: Input file must have .pdf extension")
        sys.exit(1)
    
    # Ensure output directory exists
    output_dir = os.path.dirname(md_path)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    print(f"🚀 Starting PDF to Markdown conversion...")
    print(f"📂 Input:  {pdf_path}")
    print(f"📂 Output: {md_path}")
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Failed to install required dependencies")
        sys.exit(1)
    
    success = convert_pdf_to_markdown(pdf_path, md_path)
    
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