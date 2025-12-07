# Installation Guide - iv-cvgen

Complete installation guide for the `iv-cvgen` global command.

## Quick Install

### Method 1: Automated Install (Recommended)

**Linux/macOS:**
```bash
chmod +x install.sh
./install.sh
```

**Windows:**
```bash
install.bat
```

### Method 2: Manual Install

```bash
# From the project directory
pip install -e .
```

### Method 3: Install from PyPI (when published)

```bash
pip install iv-cvgen
```

## System Requirements

### Python
- Python 3.8 or higher
- pip (Python package installer)

### System Dependencies

#### Pandoc (Required)
For document conversion (DOCX, PDF → Markdown)

**macOS:**
```bash
brew install pandoc
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install pandoc
```

**Windows:**
Download from: https://pandoc.org/installing.html

#### Node.js & NPM (Required)
For PDF generation

**macOS:**
```bash
brew install node
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install nodejs npm
```

**Windows:**
Download from: https://nodejs.org/

## Verification

After installation, verify everything works:

```bash
# Check if command is available
iv-cvgen --help

# Check version
iv-cvgen --version

# Validate configuration
iv-cvgen validate
```

Expected output:
```
usage: iv-cvgen [-h]
                {generate-resume,convert,cleanup,viewer,validate,profile,backlog,llm-status}
                ...

Personalized Resume Generation Tool - Automated resume tailoring and job match analysis
...
```

## LLM Provider Setup (Optional)

To use LLM-integrated processing, install your preferred LLM CLI tool:

### Cursor
Download from: https://cursor.sh

### Claude
```bash
npm install -g @anthropic-ai/claude-cli
```

### Gemini
```bash
npm install -g @google-ai/generativelanguage-cli
```

### Codex
```bash
npm install -g openai
```

## Configuration

After installation, iv-cvgen will create default configuration files:

```
.
├── config.yaml          # Main configuration
├── workspace/          # Working directories
│   ├── input/          # Place your input files here
│   ├── output/         # Generated CVs appear here
│   ├── temp/           # Temporary processing files
│   └── reports/        # Analysis reports
└── logs/               # Application logs
```

## Troubleshooting

### Command Not Found

If `iv-cvgen` is not found after installation:

1. **Check pip install location:**
```bash
pip show iv-cvgen
```

2. **Ensure Python scripts directory is in PATH:**
```bash
# Linux/macOS
echo $PATH | grep -o "[^:]*python[^:]*"

# Windows
echo %PATH% | findstr Python
```

3. **Reinstall with --user flag:**
```bash
pip install --user -e .
```

### Import Errors

If you see module import errors:

```bash
# Reinstall dependencies
pip install -r requirements.txt

# Or reinstall the package
pip install -e . --force-reinstall
```

### Permission Errors

**Linux/macOS:**
```bash
# Install with user permissions
pip install --user -e .

# Or use sudo (not recommended)
sudo pip install -e .
```

**Windows:**
Run Command Prompt or PowerShell as Administrator

### Python Version Issues

Check your Python version:
```bash
python --version
```

If you're using Python 3.7 or lower, upgrade to Python 3.8+:
```bash
# Using pyenv (recommended)
pyenv install 3.11
pyenv global 3.11

# Or download from python.org
```

## Uninstallation

To remove iv-cvgen:

```bash
pip uninstall iv-cvgen
```

To remove all data:
```bash
# Remove configuration and workspace
rm -rf workspace/ logs/ config.yaml

# Windows
rmdir /s workspace logs
del config.yaml
```

## Development Installation

For development work:

```bash
# Clone the repository
git clone https://github.com/your-org/iv-cvgen.git
cd iv-cvgen

# Install in editable mode with dev dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/
```

## Next Steps

After successful installation:

1. Read the [Quick Start Guide](QUICKSTART.md)
2. Review the [full README](README.md)
3. Place your CV and job description in `workspace/input/`
4. Run: `iv-cvgen generate-resume --llm-provider cursor`

## Support

If you encounter issues:

1. Check [QUICKSTART.md](QUICKSTART.md) for common solutions
2. Review [README.md](README.md) for detailed documentation
3. Check logs in `logs/` directory
4. Run: `iv-cvgen validate` to check configuration

For bugs and feature requests, please open an issue on GitHub.
