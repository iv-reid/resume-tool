#!/usr/bin/env python3
"""
EPAM CV Processing Tool - Installation Test
Tests the installation and basic functionality.
"""

import sys
import os
from pathlib import Path

def test_imports():
    """Test that all required modules can be imported."""
    print("🔧 Testing imports...")
    
    try:
        # Test CLI modules
        from cli.config_manager import ConfigManager
        from cli.batch_processor import BatchProcessor
        from cli.logger import CVProcessorLogger
        from cli.progress_tracker import ProgressTracker
        from cli.config_validator import ConfigValidator
        print("✅ CLI modules imported successfully")
        
        # Test markdown viewer (optional)
        try:
            from cli.markdown_viewer import MarkdownViewer
            print("✅ Markdown viewer imported successfully")
        except ImportError as e:
            print(f"⚠️  Markdown viewer not available: {e}")
        
        # Test external dependencies
        import yaml
        import json
        print("✅ Core dependencies available")
        
        # Test optional dependencies
        try:
            import flask
            print("✅ Flask available")
        except ImportError:
            print("⚠️  Flask not available (required for web viewer)")
        
        try:
            from tqdm import tqdm
            print("✅ tqdm available")
        except ImportError:
            print("⚠️  tqdm not available (progress bars will be simple)")
        
        try:
            from jsonschema import validate
            print("✅ jsonschema available")
        except ImportError:
            print("⚠️  jsonschema not available (configuration validation disabled)")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False

def test_configuration():
    """Test configuration management."""
    print("🔧 Testing configuration...")
    
    try:
        from cli.config_manager import ConfigManager
        config_manager = ConfigManager()
        
        # Test basic configuration access
        workspace_dir = config_manager.get('workspace.input_dir')
        if workspace_dir:
            print("✅ Configuration loaded successfully")
        else:
            print("❌ Configuration not loaded properly")
            return False
        
        # Test workspace directory creation
        config_manager.ensure_workspace_dirs()
        print("✅ Workspace directories created")
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def test_file_conversion():
    """Test file conversion capabilities."""
    print("🔧 Testing file conversion...")
    
    try:
        # Test if conversion scripts exist
        scripts_dir = Path("tools/scripts")
        required_scripts = [
            "convert_docx_to_md.py",
            "convert_pdf_to_md.py", 
            "convert_txt_to_md.py",
            "convert_md_to_pdf.py",
            "cleanup_files.py"
        ]
        
        for script in required_scripts:
            script_path = scripts_dir / script
            if script_path.exists():
                print(f"✅ {script} found")
            else:
                print(f"❌ {script} not found")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ File conversion test failed: {e}")
        return False

def test_workspace_structure():
    """Test workspace directory structure."""
    print("🔧 Testing workspace structure...")
    
    try:
        required_dirs = [
            "workspace/input",
            "workspace/output",
            "workspace/temp", 
            "workspace/reports",
            "config",
            "config/templates",
            "config/validation",
            "tools/scripts",
            "tools/assets"
        ]
        
        for dir_path in required_dirs:
            if Path(dir_path).exists():
                print(f"✅ {dir_path} exists")
            else:
                print(f"❌ {dir_path} missing")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ Workspace structure test failed: {e}")
        return False

def test_cli_interface():
    """Test CLI interface."""
    print("🔧 Testing CLI interface...")
    
    try:
        # Test if main.py exists and is executable
        main_script = Path("main.py")
        if not main_script.exists():
            print("❌ main.py not found")
            return False
        
        # Test CLI help
        import subprocess
        result = subprocess.run([sys.executable, "main.py", "--help"], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ CLI interface working")
            return True
        else:
            print(f"❌ CLI interface failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ CLI interface test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 EPAM CV Processing Tool - Installation Test")
    print("=" * 50)
    
    tests = [
        ("Import Test", test_imports),
        ("Configuration Test", test_configuration),
        ("File Conversion Test", test_file_conversion),
        ("Workspace Structure Test", test_workspace_structure),
        ("CLI Interface Test", test_cli_interface)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 {test_name}")
        print("-" * 30)
        
        if test_func():
            passed += 1
            print(f"✅ {test_name} PASSED")
        else:
            print(f"❌ {test_name} FAILED")
    
    print(f"\n📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Installation is working correctly.")
        print("\nNext steps:")
        print("1. Place your job description and CV files in workspace/input/")
        print("2. Run: python main.py process")
        print("3. Or start the web viewer: python main.py viewer")
        return 0
    else:
        print("⚠️  Some tests failed. Please check the installation.")
        print("Run 'python setup.py' to reinstall dependencies.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
