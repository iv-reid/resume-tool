"""
Workspace Utilities
Provides functions for managing workspace directories in a cross-platform, permission-safe way.
"""

import os
from pathlib import Path
from typing import Optional


def get_workspace_dir(subdir: Optional[str] = None) -> Path:
    """
    Get the workspace directory, using a safe location that works globally.

    Priority:
    1. IV_CVGEN_WORKSPACE environment variable (if set)
    2. Current directory if writable and contains marker files
    3. User home directory: ~/.iv-cvgen/workspace
    4. Temp directory as last fallback

    Args:
        subdir: Optional subdirectory within workspace (e.g., "backlog", "output")

    Returns:
        Path to workspace directory
    """
    # Check for environment variable override
    env_workspace = os.getenv('IV_CVGEN_WORKSPACE')
    if env_workspace:
        base = Path(env_workspace)
    else:
        # Check if current directory is writable and looks like a project directory
        cwd = Path.cwd()
        if _is_project_directory(cwd) and _is_writable(cwd):
            # Use workspace/ in current directory (project mode)
            base = cwd / 'workspace'
        else:
            # Use user-specific directory (global mode)
            base = Path.home() / '.iv-cvgen' / 'workspace'

            # Fallback to temp if home is not writable
            if not _is_writable(Path.home()):
                import tempfile
                base = Path(tempfile.gettempdir()) / 'iv-cvgen' / 'workspace'

    # Add subdirectory if specified
    workspace_path = base / subdir if subdir else base

    # Create directory with proper error handling
    try:
        workspace_path.mkdir(parents=True, exist_ok=True)
    except PermissionError:
        # If we can't create it, fall back to temp directory
        import tempfile
        workspace_path = Path(tempfile.gettempdir()) / 'iv-cvgen' / 'workspace'
        if subdir:
            workspace_path = workspace_path / subdir
        workspace_path.mkdir(parents=True, exist_ok=True)

    return workspace_path


def _is_project_directory(path: Path) -> bool:
    """
    Check if the given path looks like the iv-cvgen project directory.

    Args:
        path: Directory to check

    Returns:
        True if this looks like the project directory
    """
    # Look for project marker files
    markers = [
        'setup.py',
        'pyproject.toml',
        'cv_gen_cli.py',
        'main.py'
    ]

    # If at least 2 markers exist, assume it's the project directory
    found_markers = sum(1 for marker in markers if (path / marker).exists())
    return found_markers >= 2


def _is_writable(path: Path) -> bool:
    """
    Check if a directory is writable.

    Args:
        path: Directory to check

    Returns:
        True if directory is writable
    """
    try:
        # Try to create a test file
        test_file = path / '.write_test'
        test_file.touch()
        test_file.unlink()
        return True
    except (PermissionError, OSError):
        return False


def get_logs_dir() -> Path:
    """
    Get the logs directory in a safe location.

    Returns:
        Path to logs directory
    """
    # Check for environment variable override
    env_logs = os.getenv('IV_CVGEN_LOGS')
    if env_logs:
        logs_path = Path(env_logs)
    else:
        # Use user-specific directory
        logs_path = Path.home() / '.iv-cvgen' / 'logs'

        # Fallback to temp if home is not writable
        if not _is_writable(Path.home()):
            import tempfile
            logs_path = Path(tempfile.gettempdir()) / 'iv-cvgen' / 'logs'

    # Create directory
    try:
        logs_path.mkdir(parents=True, exist_ok=True)
    except PermissionError:
        import tempfile
        logs_path = Path(tempfile.gettempdir()) / 'iv-cvgen' / 'logs'
        logs_path.mkdir(parents=True, exist_ok=True)

    return logs_path
