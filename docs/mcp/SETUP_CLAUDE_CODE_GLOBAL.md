# Setup iv-cvgen Globally for Claude Code (VS Code)

## Current Status

You've successfully added iv-cvgen locally, but it needs to be configured globally.

## Global Setup for Claude Code

### Method 1: VS Code User Settings (Recommended)

1. **Open VS Code User Settings (JSON)**
   - Press `Ctrl+Shift+P`
   - Type: `Preferences: Open User Settings (JSON)`
   - Press Enter

2. **Add this configuration**:
   ```json
   {
     "claude.mcpServers": {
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

   **Note**: If you already have other settings, just add the `"claude.mcpServers"` section.

3. **Save the file** (`Ctrl+S`)

4. **Reload VS Code**
   - Press `Ctrl+Shift+P`
   - Type: `Reload Window`
   - Press Enter

### Method 2: Claude CLI in iv-cvgen Directory

Navigate to the iv-cvgen directory and add it:

```bash
cd C:\code\gen-cv-main
claude mcp add iv-cvgen "python -m mcp.server_stdio"
```

This creates a `.claude.json` in the iv-cvgen directory that Claude Code will find.

### Method 3: Edit Global Claude Config (Advanced)

1. **Find your global Claude config**:
   ```
   %USERPROFILE%\.claude\config.json
   ```
   Or: `C:\Users\ivrei\.claude\config.json`

2. **Edit the file** and add:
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

## Verification

After setup:

1. **Reload VS Code** (`Ctrl+Shift+P` → "Reload Window")

2. **Open any project** (to test it's global)

3. **Open Claude Code panel**

4. **Ask Claude**:
   ```
   Can you list the MCP tools you have access to?
   ```

   **Expected response**: Claude should list 25 iv-cvgen tools.

5. **Test a tool**:
   ```
   Use the get_workspace_status MCP tool to check my iv-cvgen workspace
   ```

## Quick Commands for PowerShell

Run these commands to set up globally:

```powershell
# Option A: Add to VS Code User Settings
code "$env:APPDATA\Code\User\settings.json"

# Option B: Add via CLI from iv-cvgen directory
cd C:\code\gen-cv-main
claude mcp add iv-cvgen "python -m mcp.server_stdio"
```

## Configuration Template

Copy this entire block into your VS Code User Settings JSON:

```json
{
  "claude.mcpServers": {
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

## Troubleshooting

### Can't find User Settings JSON
- Press `Ctrl+Shift+P`
- Type: `settings json`
- Select: "Preferences: Open User Settings (JSON)"

### MCP tools not showing
1. Check the path in `cwd` is correct
2. Verify Python is in PATH: `python --version`
3. Test MCP server: `cd C:\code\gen-cv-main && python -m mcp.server_stdio`
4. Check Claude Code extension is installed and enabled

### "Module not found" error
Make sure `PYTHONPATH` in the config points to `C:\\code\\gen-cv-main`

## What You Get

Once configured globally, you can use iv-cvgen from ANY VS Code project:

- ✅ 25 MCP tools available everywhere
- ✅ Access to your profile data
- ✅ Resume generation from any project
- ✅ Task management across projects
- ✅ Workspace operations

## Test Commands

After setup, test with these in Claude Code:

```
Show me what MCP tools are available
```

```
Get my workspace status using the get_workspace_status tool
```

```
List the files in my profiles directory using MCP
```

```
Read my professional summary from workspace/profiles/default/summary.md
```

## Next Steps

1. Choose a method above (Method 1 recommended)
2. Apply the configuration
3. Reload VS Code
4. Test with the commands above
5. Start generating resumes!

---

**Recommended**: Use **Method 1** (VS Code User Settings) - it's the most reliable and easiest to manage.
