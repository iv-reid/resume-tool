# Quick MCP Setup for Gemini

## TL;DR - 3 Steps to Connect Gemini

### Step 1: Find Your Gemini Config Directory

**Windows:**
```
%APPDATA%\Gemini\gemini_desktop_config.json
```
Full path usually: `C:\Users\YourName\AppData\Roaming\Gemini\gemini_desktop_config.json`

**macOS:**
```
~/Library/Application Support/Gemini/gemini_desktop_config.json
```

**Linux:**
```
~/.config/Gemini/gemini_desktop_config.json
```

### Step 2: Copy the Configuration

Copy the file `gemini_desktop_config.json` from this directory to your Gemini config directory.

**IMPORTANT**: Edit the `cwd` path to match your actual installation path!

```json
{
  "mcpServers": {
    "iv-cvgen": {
      "command": "python",
      "args": ["-m", "mcp.server_stdio"],
      "cwd": "C:\\code\\gen-cv-main",  <- CHANGE THIS TO YOUR PATH
      "env": {
        "PYTHONPATH": "C:\\code\\gen-cv-main"  <- AND THIS
      }
    }
  }
}
```

### Step 3: Restart Gemini Desktop

1. Quit Gemini Desktop completely
2. Restart the application
3. Gemini now has access to 25 MCP tools!

---

## Test It Works

In Gemini Desktop, try asking:

```
Can you check my workspace status using MCP?
```

Gemini should respond with information about your workspace directories, files, and tasks!

Or try:

```
What MCP tools do you have available?
```

Gemini will list all 25 iv-cvgen tools.

---

## What Gemini Can Do Now

Once connected, you can ask Gemini to:

### Check Status
```
Check my iv-cvgen workspace status
```

### Create Tasks
```
Create a resume generation task for a Senior Python Developer position at TechCorp
```

### List and Manage Tasks
```
Show me all pending resume tasks
```

```
Start task TASK-20251027-001
```

```
Complete task TASK-123 with a match score of 92
```

### Read Files
```
Read the job description from workspace/input/job.md
```

```
List all files in the output directory
```

### Generate Resumes
```
Generate a resume for profile PROF-001 using the job description in workspace/input/
```

### Validate Quality
```
Validate the outputs for task TASK-001
```

```
Check the quality standards for the resume in workspace/output/John_Doe_Resume.md
```

### Handle Errors
```
Get error context for task TASK-123
```

```
Suggest fixes for the errors in task TASK-123
```

```
Retry task TASK-123 with the suggested fixes
```

---

## Verify Setup Manually

Before setting up Gemini, you can test the MCP server works:

```bash
cd c:\code\gen-cv-main
python test_mcp_stdio.py
```

You should see:
```
[SUCCESS] MCP STDIO Server Test Complete!
```

---

## Troubleshooting

### "MCP server not responding"

1. Make sure Python is in your PATH
2. Verify the `cwd` path is correct in config
3. Check that iv-cvgen is installed: `pip show iv-cvgen`
4. Restart Gemini Desktop

### "Module not found"

Add PYTHONPATH to the config:
```json
"env": {
  "PYTHONPATH": "C:\\code\\gen-cv-main"
}
```

### Still not working?

Run the test script:
```bash
python test_mcp_stdio.py
```

This will show you exactly what's wrong.

---

## What's Next?

Once set up, Gemini can work autonomously on your CV generation tasks!

See the full documentation:
- [MCP_SETUP_GUIDE.md](MCP_SETUP_GUIDE.md) - Complete setup guide
- [docs/MCP_AGENT_TOOLS.md](docs/MCP_AGENT_TOOLS.md) - All 25 MCP tools
- [docs/AGENT_ENHANCEMENTS.md](docs/AGENT_ENHANCEMENTS.md) - Agent capabilities

---

## Support

If you need help:
1. Run `python test_mcp_stdio.py` to verify the server works
2. Check Gemini Desktop logs (Help > Show Logs)
3. Review the full setup guide: [MCP_SETUP_GUIDE.md](MCP_SETUP_GUIDE.md)

Enjoy autonomous CV generation with Gemini! 🚀
