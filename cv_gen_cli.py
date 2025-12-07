#!/usr/bin/env python3
"""
iv-cvgen CLI entry point
This module provides the global command entry point for iv-cvgen
"""

import sys
from pathlib import Path

# Add the package root to Python path
package_root = Path(__file__).parent
sys.path.insert(0, str(package_root))

# Import and run the main CLI
from main import main

if __name__ == '__main__':
    sys.exit(main())
