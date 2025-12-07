# Setup MCP for Claude - Quick Start

## ✅ Step 1: Installation Complete

Your global command `iv-cvgen` is now installed and working!

```
✓ iv-cvgen command: READY
✓ MCP server: 25 tools READY
✓ Profile data: ORGANIZED
✓ Templates: AVAILABLE
```

---

## 🚀 Step 2: Configure Claude Desktop

### Find Your Config File

**Windows:**
```
%APPDATA%\Claude\claude_desktop_config.json
```

**Full path (usually):**
```
C:\Users\YourUsername\AppData\Roaming\Claude\claude_desktop_config.json
```

**macOS:**
```
~/Library/Application Support/Claude/claude_desktop_config.json
```

**Linux:**
```
~/.config/Claude/claude_desktop_config.json
```

### Open Windows Explorer to Config Location

Press `Win + R`, then paste:
```
%APPDATA%\Claude
```

---

## 📝 Step 3: Add This Configuration

Open `claude_desktop_config.json` (create if it doesn't exist) and add:

```json
{
  "mcpServers": {
    "iv-cvgen": {
      "command": "python",
      "args": ["-m", "mcp.server_stdio"],
      "cwd": "C:\\code\\gen-cv-main",
      "env": {
        "PYTHONPATH": "C:\\code\\gen-cv-main"
      }
    }
  }
}
```

**⚠️ IMPORTANT:** If your project is in a different location, update the `cwd` and `PYTHONPATH` paths!

### Quick Copy

I've created a template file for you:
```
C:\code\gen-cv-main\claude_desktop_config.json
```

**To use it:**
1. Copy that file to `%APPDATA%\Claude\`
2. Edit it if your path is different from `C:\code\gen-cv-main`

---

## 🔄 Step 4: Restart Claude Desktop

1. **Quit Claude Desktop** completely (not just close the window)
   - Right-click system tray icon → Quit
   - Or use Task Manager to ensure it's closed

2. **Restart Claude Desktop**

3. **Wait for it to fully load** (may take a few seconds on first start with MCP)

---

## ✅ Step 5: Test It Works

In Claude Desktop, type:

```
Can you check my workspace status using MCP?
```

**Expected Response:**
Claude should use the `get_workspace_status` MCP tool and tell you about:
- Your workspace directories
- Number of files
- Task count
- System status

### Other Test Commands

```
What MCP tools do you have available?
```
Claude should list 25 iv-cvgen tools.

```
List the files in my profiles directory
```
Claude should show your profile data files.

```
Read my professional summary from workspace/profiles/default/summary.md
```
Claude should read and show your summary.

---

## 🎯 What You Can Do Now

Once MCP is connected, ask Claude things like:

### Check Your Setup
```
Show me my profile data files and what templates are available
```

### Generate a Resume
```
I have a job description for a Senior Python Developer role at TechCorp.
The file is in workspace/input/techcorp_job.pdf.
Please generate a tailored resume using my default profile.
Use the skills-focused template since it's a technical role.
```

### Review Quality
```
Check the quality of the resume you just generated
```

### Get Status
```
Show me all my resume generation tasks and their status
```

### Create Tasks
```
Create a task to generate a resume for the Microsoft Senior DevOps Engineer position.
Set it as high priority.
```

---

## 🔧 Troubleshooting

### "I don't see any MCP tools"

**Solution 1:** Check Claude Desktop was fully restarted
- Quit completely (not minimize)
- Wait 5 seconds
- Restart

**Solution 2:** Check the config file path
```powershell
# In PowerShell, verify the file exists:
Get-Content "$env:APPDATA\Claude\claude_desktop_config.json"
```

**Solution 3:** Verify Python path
```bash
# Test the MCP server manually:
cd C:\code\gen-cv-main
python -m mcp.server_stdio
```
Should output JSON with capabilities.

### "Module not found" error

**Solution:** Check PYTHONPATH in config matches your installation

### "Permission denied"

**Solution:** Run Claude Desktop with normal user permissions (not as admin)

---

## 📊 What's Available

Once connected, you have access to:

### Task Management (8 tools)
- create_task, get_task, update_task
- list_tasks, start_task, complete_task
- add_dependency, get_task_statistics

### Workspace & Files (4 tools)
- get_workspace_status
- get_file_contents
- list_workspace_files
- get_processing_history

### Resume Generation (3 tools)
- create_resume_task
- generate_resume
- analyze_job_match

### Quality & Validation (2 tools)
- validate_outputs
- check_quality_standards

### Agent Capabilities (2 tools)
- get_agent_capabilities
- get_system_info

### Error Handling (3 tools)
- retry_failed_task
- get_error_context
- suggest_fixes

### Instructions (3 tools)
- get_task_instructions
- list_instruction_templates
- create_instruction_template

**Total: 25 MCP tools at your disposal!**

---

## 🎓 Learning More

### Quick Reference
- [README_MCP_SETUP.md](README_MCP_SETUP.md) - Quick setup guide
- [MCP_SETUP_GUIDE.md](MCP_SETUP_GUIDE.md) - Complete guide with troubleshooting

### Documentation
- [docs/MCP_AGENT_TOOLS.md](docs/MCP_AGENT_TOOLS.md) - All 25 tools documented
- [docs/AGENT_ENHANCEMENTS.md](docs/AGENT_ENHANCEMENTS.md) - Agent capabilities

### Usage Guides
- [PROFILE_AND_TEMPLATE_GUIDE.md](PROFILE_AND_TEMPLATE_GUIDE.md) - Profile & templates
- [config/LLM_WORKFLOW_INSTRUCTIONS.md](config/LLM_WORKFLOW_INSTRUCTIONS.md) - Complete workflow

---

## 🎉 Success Indicators

You'll know it's working when:

1. ✅ Claude responds to "check workspace status" with actual data
2. ✅ Claude can list your profile files
3. ✅ Claude can read file contents
4. ✅ Claude can create and manage tasks
5. ✅ Claude can generate resumes

---

## 📞 Need Help?

If you encounter issues:

1. **Check logs:**
   - Claude Desktop: Help → Show Logs
   - Look for MCP connection messages

2. **Test manually:**
   ```bash
   cd C:\code\gen-cv-main
   python test_mcp_stdio.py
   ```

3. **Verify installation:**
   ```bash
   iv-cvgen --help
   python -c "from mcp.server import ResumeGenerationMCPServer; print('OK')"
   ```

4. **Review full guide:** [MCP_SETUP_GUIDE.md](MCP_SETUP_GUIDE.md)

---

## 🚀 You're Ready!

Your system is now set up for autonomous AI-powered resume generation!

**Current Status:**
- ✅ iv-cvgen installed globally
- ✅ MCP server ready (25 tools)
- ✅ Profile data organized
- ✅ Templates available
- ⏳ Awaiting Claude Desktop configuration

**Next:** Follow Step 2-5 above to connect Claude Desktop!
