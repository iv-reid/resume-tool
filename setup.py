#!/usr/bin/env python3
"""
iv-cvgen - AI-powered CV generation and job matching tool
Setup configuration for package installation
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding="utf-8")

setup(
    name="iv-cvgen",
    version="1.0.0",
    description="AI-powered CV generation and job matching tool with LLM integration",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="ivai CV Team",
    author_email="cv-tools@ivai.com",
    url="https://github.com/ivai/cv-processor",
    packages=find_packages(include=["cli", "cli.*", "iv_cvgen_mcp", "iv_cvgen_mcp.*", "tools", "tools.*"]),
    include_package_data=True,
    package_data={
        "": ["*.yaml", "*.md", "*.json", "*.css", "*.js", "*.html", "*.png", "*.jpg"],
    },
    entry_points={
        "console_scripts": [
            "iv-cvgen=cv_gen_cli:main",
            "iv-cvgen-mcp=iv_cvgen_mcp.server_stdio_new:main",
        ],
    },
    py_modules=["cv_gen_cli", "main"],
    python_requires=">=3.8",
    install_requires=[
        "python-docx>=0.8.11",
        "PyPDF2>=3.0.1",
        "PyYAML>=6.0",
        "flask>=2.3.0",
        "flask-cors>=4.0.0",
        "tqdm>=4.65.0",
        "jsonschema>=4.17.0",
        "markdown>=3.4.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "black>=23.7.0",
            "flake8>=6.0.0",
            "mypy>=1.5.0",
        ],
        "enhanced": [
            "pdfplumber>=0.9.0",
            "pymupdf>=1.23.0",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Other Audience",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Office/Business",
        "Topic :: Text Processing :: Markup :: Markdown",
    ],
    keywords="cv resume job-matching llm ai recruitment",
    project_urls={
        "Documentation": "https://github.com/ivai/cv-processor#readme",
        "Source": "https://github.com/ivai/cv-processor",
        "Tracker": "https://github.com/ivai/cv-processor/issues",
    },
)
