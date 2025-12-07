#!/usr/bin/env python3
"""
DOCX to Markdown Converter for CV Files
Converts Word documents (.docx) to Markdown format while preserving structure and content.
"""

import os
import sys
import subprocess
from pathlib import Path

def install_dependencies():
    """Install required dependencies if not present."""
    try:
        import docx
        print("✅ python-docx is available")
    except ImportError:
        print("📦 Installing python-docx...")
        try:
            subprocess.run([sys.executable, '-m', 'pip', 'install', 'python-docx'], 
                         check=True, capture_output=True)
            print("✅ python-docx installed successfully")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install python-docx: {e}")
            print("Please install manually: pip install python-docx")
            sys.exit(1)

def convert_docx_to_markdown(docx_path, md_path):
    """Convert DOCX file to Markdown format."""
    try:
        from docx import Document
        import re
        
        print(f"📄 Reading DOCX file: {docx_path}")
        doc = Document(docx_path)
        
        markdown_lines = []
        current_list_level = 0
        
        for paragraph in doc.paragraphs:
            text = paragraph.text.strip()
            if not text:
                # Add blank line for empty paragraphs
                markdown_lines.append("")
                continue
                
            # Detect if this is a heading based on style or formatting
            style_name = paragraph.style.name.lower() if paragraph.style.name else ""
            
            if "heading 1" in style_name or "title" in style_name:
                markdown_lines.append(f"# {text}")
            elif "heading 2" in style_name:
                markdown_lines.append(f"## {text}")
            elif "heading 3" in style_name:
                markdown_lines.append(f"### {text}")
            elif "heading 4" in style_name:
                markdown_lines.append(f"#### {text}")
            elif text.startswith("•") or text.startswith("-") or text.startswith("*"):
                # Convert bullet points
                clean_text = re.sub(r'^[•\-\*]\s*', '', text)
                markdown_lines.append(f"• {clean_text}")
            elif re.match(r'^\d+\.', text.strip()):
                # Convert numbered lists
                markdown_lines.append(text)
            elif paragraph.runs and any(run.bold for run in paragraph.runs if run.text.strip()):
                # Handle bold text - likely section headers
                # Extract bold parts and regular parts
                bold_parts = []
                regular_parts = []
                current_text = ""
                
                for run in paragraph.runs:
                    if run.bold and run.text.strip():
                        if current_text:
                            regular_parts.append(current_text)
                            current_text = ""
                        bold_parts.append(run.text.strip())
                    else:
                        current_text += run.text
                
                if current_text.strip():
                    regular_parts.append(current_text.strip())
                
                # Format based on structure
                if bold_parts and not regular_parts:
                    # Entire paragraph is bold - likely a section header
                    markdown_lines.append(f"**{' '.join(bold_parts)}**")
                elif bold_parts and regular_parts:
                    # Mixed bold and regular - format appropriately
                    formatted_text = f"**{' '.join(bold_parts)}**: {' '.join(regular_parts)}"
                    markdown_lines.append(formatted_text)
                else:
                    markdown_lines.append(text)
            else:
                # Regular paragraph
                markdown_lines.append(text)
        
        # Write to markdown file
        print(f"📝 Writing Markdown file: {md_path}")
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(markdown_lines))
            
        print(f"✅ Successfully converted DOCX to Markdown")
        return True
        
    except Exception as e:
        print(f"❌ Error converting DOCX to Markdown: {e}")
        return False

def convert_using_pandoc(docx_path, md_path):
    """Fallback: Convert using pandoc if available."""
    try:
        print("🔄 Attempting conversion using pandoc...")
        cmd = ['pandoc', docx_path, '-o', md_path, '--wrap=none']
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ Successfully converted using pandoc")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"❌ Pandoc conversion failed: {e}")
        return False

def main():
    """Main conversion function."""
    if len(sys.argv) != 3:
        print("Usage: python3 convert_docx_to_md.py <input_docx_file> <output_md_file>")
        print("\nExample:")
        print("  python3 tools/scripts/convert_docx_to_md.py 'workspace/input/Candidate Name - CV.docx' 'workspace/temp/Candidate Name - CV.md'")
        sys.exit(1)
    
    docx_path = sys.argv[1]
    md_path = sys.argv[2]
    
    # Validate input file exists
    if not os.path.exists(docx_path):
        print(f"❌ Error: Input file '{docx_path}' not found")
        sys.exit(1)
    
    # Validate input file extension
    if not docx_path.lower().endswith('.docx'):
        print(f"❌ Error: Input file must have .docx extension")
        sys.exit(1)
    
    # Ensure output directory exists
    output_dir = os.path.dirname(md_path)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    print(f"🚀 Starting DOCX to Markdown conversion...")
    print(f"📂 Input:  {docx_path}")
    print(f"📂 Output: {md_path}")
    
    # Install dependencies
    install_dependencies()
    
    # Try python-docx conversion first
    success = convert_docx_to_markdown(docx_path, md_path)
    
    # Fallback to pandoc if python-docx fails
    if not success:
        print("🔄 Trying pandoc as fallback...")
        success = convert_using_pandoc(docx_path, md_path)
    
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