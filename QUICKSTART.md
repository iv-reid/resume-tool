# iv-cvgen Quick Start Guide

Get started with `iv-cvgen` in 5 minutes!

## Installation

### Option 1: Quick Install (Linux/macOS)
```bash
chmod +x install.sh
./install.sh
```

### Option 2: Quick Install (Windows)
```bash
install.bat
```

### Option 3: Manual Install
```bash
pip install -e .
```

## First Run

1. **Verify Installation**
```bash
iv-cvgen --help
```

2. **Prepare Your Files**
   - Create a job description file (`.txt`, `.md`, `.pdf`, or `.docx`)
   - Have your CV ready in any supported format
   - Place both in `workspace/input/`

3. **Generate Your Resume**

   **Using LLM (Recommended):**
   ```bash
   iv-cvgen generate-resume --llm-provider cursor
   ```

   **Traditional Processing:**
   ```bash
   iv-cvgen generate-resume
   ```

4. **View Results**
```bash
iv-cvgen viewer
```

Open http://localhost:5000 in your browser to see your results!

## Common Commands

### Resume Generation
```bash
# With Cursor AI
iv-cvgen generate-resume --llm-provider cursor

# With Claude AI
iv-cvgen generate-resume --llm-provider claude

# Check status
iv-cvgen llm-status
```

### Task Management
```bash
# Create a task
iv-cvgen backlog create "Generate resume for TechCorp" --priority high

# List tasks
iv-cvgen backlog list

# View statistics
iv-cvgen backlog stats
```

### Utilities
```bash
# Start viewer
iv-cvgen viewer

# Convert files
iv-cvgen convert input.pdf output.md

# Clean workspace
iv-cvgen cleanup

# Validate setup
iv-cvgen validate
```

## What's Next?

- Read the [full documentation](README.md)
- Check out [advanced usage examples](README.md#advanced-usage)
- Learn about [MCP integration](README.md#mcp-model-context-protocol-integration)

## Need Help?

```bash
iv-cvgen --help
iv-cvgen generate-resume --help
```

For detailed documentation, see [README.md](README.md)
