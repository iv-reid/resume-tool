# Global Permissions Fix

## Problem

When running `iv-cvgen` from system directories (like `C:\Users`), the tool would fail with:

```
PermissionError: [WinError 5] Access is denied: 'logs'
```

This occurred because the application tried to create directories in the current working directory, which often lacks write permissions.

## Root Cause

Multiple components created directories relative to the current working directory:

1. **Logger** → Created `logs/` in current directory
2. **BacklogManager** → Created `workspace/backlog/` in current directory
3. **TaskStore** → Created `workspace/backlog/tasks/` in current directory
4. **MCP Server** → Used hardcoded `workspace/` paths

## Solution

Created a **workspace utilities module** ([cli/workspace_utils.py](../cli/workspace_utils.py)) that provides safe, cross-platform directory resolution:

### Directory Resolution Logic

```python
get_workspace_dir(subdir=None):
    1. Check IV_CVGEN_WORKSPACE env var (if set)
    2. Use current directory if:
       - It contains project marker files (setup.py, etc.)
       - AND it's writable
    3. Fall back to user directory: ~/.iv-cvgen/workspace
    4. Final fallback: temp directory
```

### Safe Locations

**When in project directory:**
```
./workspace/          # Uses local workspace
./workspace/backlog/
./workspace/output/
```

**When running globally:**
```
~/.iv-cvgen/workspace/          # User-specific workspace
~/.iv-cvgen/workspace/backlog/
~/.iv-cvgen/logs/               # User-specific logs
```

**Windows Example:**
```
C:\Users\ivrei\.iv-cvgen\workspace\
C:\Users\ivrei\.iv-cvgen\logs\
```

## Files Modified

### Created
- **[cli/workspace_utils.py](../cli/workspace_utils.py)** - New workspace utilities module
  - `get_workspace_dir(subdir)` - Safe workspace directory resolution
  - `get_logs_dir()` - Safe logs directory resolution
  - `_is_project_directory(path)` - Detect if in project root
  - `_is_writable(path)` - Check directory write permissions

### Updated
- **[cli/logger.py](../cli/logger.py)** - Now uses `get_logs_dir()`
- **[cli/backlog_manager.py](../cli/backlog_manager.py)** - Now uses `get_workspace_dir('backlog')`
- **[cli/profile_manager.py](../cli/profile_manager.py)** - Now uses `get_workspace_dir('profiles')`
- **[iv_cvgen_mcp/server_fastmcp.py](../iv_cvgen_mcp/server_fastmcp.py)** - Now uses `get_workspace_dir()`

## Testing

### Before Fix
```bash
PS C:\Users> iv-cvgen viewer
PermissionError: [WinError 5] Access is denied: 'logs'
```

### After Fix
```bash
PS C:\Users> iv-cvgen viewer
# Works! Uses C:\Users\ivrei\.iv-cvgen\logs\
```

### Verify Locations
```python
from cli.logger import CVProcessorLogger
from cli.workspace_utils import get_workspace_dir, get_logs_dir

print(f"Logs: {get_logs_dir()}")
print(f"Workspace: {get_workspace_dir()}")
print(f"Backlog: {get_workspace_dir('backlog')}")
```

**Output (when run globally):**
```
Logs: C:\Users\ivrei\.iv-cvgen\logs
Workspace: C:\Users\ivrei\.iv-cvgen\workspace
Backlog: C:\Users\ivrei\.iv-cvgen\workspace\backlog
```

**Output (when run in project directory):**
```
Logs: C:\Users\ivrei\.iv-cvgen\logs
Workspace: C:\code\gen-cv-main\workspace
Backlog: C:\code\gen-cv-main\workspace\backlog
```

## Benefits

✅ **Works from any directory** - No more permission errors
✅ **Smart detection** - Uses local workspace when in project
✅ **User isolation** - Each user has their own workspace
✅ **Cross-platform** - Works on Windows, macOS, Linux
✅ **Environment control** - Can override with `IV_CVGEN_WORKSPACE`
✅ **Graceful fallbacks** - Always finds a writable location

## Environment Variables

You can customize workspace location:

```bash
# Custom workspace location
export IV_CVGEN_WORKSPACE="/path/to/my/workspace"

# Custom logs location
export IV_CVGEN_LOGS="/path/to/my/logs"
```

## For Users

The tool now **works from any directory** without configuration. Your data is stored in:

- **Workspace:** `~/.iv-cvgen/workspace/`
- **Logs:** `~/.iv-cvgen/logs/`
- **Backlog:** `~/.iv-cvgen/workspace/backlog/`

## For Developers

When developing in the project directory, the tool automatically detects this and uses the local `workspace/` directory instead of the global one.

To force global mode even in project directory:
```bash
cd /path/to/project
export IV_CVGEN_WORKSPACE="$HOME/.iv-cvgen/workspace"
iv-cvgen viewer
```
