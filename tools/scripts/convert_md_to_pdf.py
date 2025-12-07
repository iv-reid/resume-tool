#!/usr/bin/env python3
"""
CV Markdown to PDF Converter
Converts refined CV markdown files to professional PDF format using Node.js/Puppeteer.
"""

import os
import sys
import subprocess
import tempfile
import json
import shutil
from pathlib import Path

def create_conversion_script():
    """Create a temporary Node.js script for PDF conversion."""
    js_script = '''
const puppeteer = require('puppeteer');
const path = require('path');
const fs = require('fs');

async function convertToPDF(htmlPath, outputPath) {
    const browser = await puppeteer.launch({
        headless: true,
        args: ['--no-sandbox', '--disable-setuid-sandbox']
    });
    
    const page = await browser.newPage();
    
    // Load the HTML file
    await page.goto(`file://${htmlPath}`, { waitUntil: 'networkidle0' });
    
    // Set viewport for consistent rendering
    await page.setViewport({ width: 1200, height: 800 });
    
    // Generate PDF with professional settings
    await page.pdf({
        path: outputPath,
        format: 'Letter',
        margin: {
            top: '0.75in',
            right: '0.75in',
            bottom: '0.75in',
            left: '0.75in'
        },
        printBackground: true,
        preferCSSPageSize: false
    });
    
    await browser.close();
    console.log(`✅ PDF successfully created: ${outputPath}`);
}

// Get command line arguments
const htmlPath = process.argv[2];
const outputPath = process.argv[3];

if (!htmlPath || !outputPath) {
    console.error('Usage: node convert.js <html_file> <pdf_file>');
    process.exit(1);
}

convertToPDF(htmlPath, outputPath).catch(error => {
    console.error('❌ Error creating PDF:', error);
    process.exit(1);
});
'''
    return js_script

def create_css_styles():
    """Create professional CSS styles for the CV."""
    css_styles = '''
/* Professional ivai CV Styling */
body {
    font-family: 'Trebuchet MS', Arial, sans-serif;
    line-height: 1.6;
    color: #000000;
    max-width: 8.5in;
    margin: 0 auto;
    padding: 0.75in;
    font-size: 10pt;
}

/* ivai Header Styling */
.ivai-header-text {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 20px 0;
    border-bottom: none;
    margin-bottom: 30px;
}

.ivai-logo-text {
    flex: 0 0 auto;
    margin-right: 20px;
    display: flex;
    align-items: center;
}

.ivai-logo-img {
    height: 50px;
    width: auto;
    display: block;
    margin: 0;
    padding: 0;
    vertical-align: middle;
}

.ivai-contact-text {
    text-align: right;
    font-family: 'Trebuchet MS', Arial, sans-serif;
    font-size: 10pt;
    line-height: 1.4;
    color: #000000;
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    justify-content: center;
}

h1 {
    color: #000000;
    font-family: Arial, sans-serif;
    font-size: 12pt;
    font-weight: bold;
    margin-top: 0;
    margin-bottom: 20px;
    padding-bottom: 5px;
    border-bottom: 1px solid #000000;
}

h2 {
    color: #000000;
    font-family: Arial, sans-serif;
    font-size: 12pt;
    font-weight: bold;
    border-bottom: none;
    padding-bottom: 5px;
    margin-top: 30px;
    margin-bottom: 15px;
}

h3 {
    color: #000000;
    font-family: Arial, sans-serif;
    font-size: 12pt;
    font-weight: bold;
    margin-top: 25px;
    margin-bottom: 10px;
}

strong {
    color: #000000;
    font-weight: bold;
}

p {
    margin-bottom: 10px;
    text-align: justify;
    font-family: 'Trebuchet MS', Arial, sans-serif;
    font-size: 10pt;
}

ul {
    margin: 10px 0;
    padding-left: 25px;
    list-style-type: disc;
}

li {
    margin-bottom: 8px;
    display: list-item;
    color: #000000;
    font-family: 'Trebuchet MS', Arial, sans-serif;
    font-size: 10pt;
}

li::marker {
    color: #000000;
}

hr {
    border: none;
    border-top: 1px solid #000000;
    margin: 20px 0;
}

/* Candidate name styling - bold text after header */
.ivai-header-text + p strong {
    font-family: Arial, sans-serif;
    font-size: 14pt;
    font-weight: bold;
    color: #000000;
    display: block;
    margin: 20px 0;
    line-height: 1.2;
    text-align: center;
}

/* Print-specific styles */
@media print {
    body {
        margin: 0;
        padding: 0.5in;
        font-size: 10pt;
    }
    
    h1 {
        font-size: 24pt;
        page-break-after: avoid;
    }
    
    h2, h3 {
        page-break-after: avoid;
    }
    
    ul, p {
        page-break-inside: avoid;
    }
}

/* Skills section formatting */
h2 + p strong, ul li strong {
    color: #000000;
    font-weight: bold;
}

/* Work experience formatting */
h3 + p strong {
    color: #000000;
}

/* Achievements list styling */
ul li {
    text-align: justify;
    list-style-type: disc;
    display: list-item;
    color: #000000;
}

/* Skills section - updated teal for category labels */
#skills + ul li strong {
    color: #000000;
}

/* Certificate formatting */
ul li strong {
    color: #000000;
}
'''
    return css_styles

def setup_node_environment():
    """Setup Node.js environment for PDF conversion."""
    print("🔧 Setting up Node.js environment...")
    
    # Define Node.js directory path
    project_root = os.getcwd()
    nodejs_dir = os.path.join(project_root, 'tools', 'nodejs')
    package_json_path = os.path.join(nodejs_dir, 'package.json')
    
    # Ensure Node.js directory exists
    os.makedirs(nodejs_dir, exist_ok=True)
    
    # Check if package.json exists in tools/nodejs
    if not os.path.exists(package_json_path):
        print("📦 Initializing Node.js project...")
        subprocess.run(['npm', 'init', '-y'], cwd=nodejs_dir, check=True, capture_output=True)
    
    # Check if puppeteer is installed
    try:
        result = subprocess.run(['npm', 'list', 'puppeteer'], cwd=nodejs_dir, capture_output=True, text=True)
        if 'puppeteer' not in result.stdout:
            print("📦 Installing Puppeteer...")
            subprocess.run(['npm', 'install', 'puppeteer', '--yes'], cwd=nodejs_dir, check=True)
    except subprocess.CalledProcessError:
        print("📦 Installing Puppeteer...")
        subprocess.run(['npm', 'install', 'puppeteer', '--yes'], cwd=nodejs_dir, check=True)

def convert_md_to_html(md_file_path, output_dir):
    """Convert Markdown to HTML using pandoc."""
    print(f"📄 Converting {md_file_path} to HTML...")
    
    html_file_path = os.path.join(output_dir, 'temp_cv.html')
    css_file_path = os.path.join(output_dir, 'cv-style.css')
    
    # Copy ivai logo to output directory
    project_root = os.getcwd()
    logo_source = os.path.join(project_root, 'tools', 'assets', 'ivai_logo.svg')
    logo_dest = os.path.join(output_dir, 'ivai_logo.svg')
    
    if os.path.exists(logo_source):
        shutil.copy2(logo_source, logo_dest)
        print(f"📋 Copied ivai logo to: {logo_dest}")
    else:
        print(f"⚠️  Warning: ivai logo not found at {logo_source}")
    
    # Create CSS file
    with open(css_file_path, 'w') as f:
        f.write(create_css_styles())
    
    # Create a temporary header file for CSS inclusion
    header_file_path = os.path.join(output_dir, 'header.html')
    with open(header_file_path, 'w') as f:
        f.write(f'<link rel="stylesheet" type="text/css" href="{css_file_path}">')
    
    # Convert MD to HTML with CSS (enable raw HTML processing)
    cmd = [
        'pandoc', 
        md_file_path, 
        '-o', html_file_path,
        '--standalone',
        '--from', 'markdown+raw_html',
        '--include-in-header', header_file_path
    ]
    
    try:
        subprocess.run(cmd, check=True, capture_output=True)
        return html_file_path
    except subprocess.CalledProcessError as e:
        print(f"❌ Error converting MD to HTML: {e}")
        sys.exit(1)

def convert_html_to_pdf(html_file_path, pdf_file_path, temp_dir):
    """Convert HTML to PDF using Node.js/Puppeteer."""
    print(f"🔄 Converting HTML to PDF...")
    
    # Create conversion script in the Node.js directory (where node_modules exists)
    project_root = os.getcwd()
    nodejs_dir = os.path.join(project_root, 'tools', 'nodejs')
    js_script_path = os.path.join(nodejs_dir, 'temp_convert.js')
    with open(js_script_path, 'w') as f:
        f.write(create_conversion_script())
    
    # Run conversion from Node.js directory
    try:
        result = subprocess.run([
            'node', 'temp_convert.js', 
            os.path.abspath(html_file_path), 
            os.path.abspath(pdf_file_path)
        ], cwd=nodejs_dir, check=True, capture_output=True, text=True)
        print(result.stdout)
        
        # Clean up temporary JS file
        os.remove(js_script_path)
    except subprocess.CalledProcessError as e:
        # Clean up temporary JS file even on error
        if os.path.exists(js_script_path):
            os.remove(js_script_path)
        print(f"❌ Error converting HTML to PDF: {e}")
        print(f"Stderr: {e.stderr}")
        sys.exit(1)

def main():
    """Main conversion function."""
    if len(sys.argv) != 3:
        print("Usage: python3 convert_md_to_pdf.py <input_md_file> <output_pdf_file>")
        print("\nExample:")
        print("  python3 tools/scripts/convert_md_to_pdf.py 'workspace/output/Candidate Name - Professional Title.md' 'workspace/output/Candidate Name - Professional Title.pdf'")
        sys.exit(1)
    
    md_file_path = sys.argv[1]
    pdf_file_path = sys.argv[2]
    
    # Validate input file exists
    if not os.path.exists(md_file_path):
        print(f"❌ Error: Input file '{md_file_path}' not found")
        sys.exit(1)
    
    # Ensure output directory exists
    output_dir = os.path.dirname(pdf_file_path)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    print(f"🚀 Starting CV conversion...")
    print(f"📂 Input:  {md_file_path}")
    print(f"📂 Output: {pdf_file_path}")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        try:
            # Setup Node.js environment
            setup_node_environment()
            
            # Convert MD to HTML
            html_file_path = convert_md_to_html(md_file_path, temp_dir)
            
            # Convert HTML to PDF
            convert_html_to_pdf(html_file_path, pdf_file_path, temp_dir)
            
            print(f"✅ Conversion completed successfully!")
            print(f"📄 PDF saved to: {pdf_file_path}")
            
        except Exception as e:
            print(f"❌ Conversion failed: {e}")
            sys.exit(1)

if __name__ == "__main__":
    main()