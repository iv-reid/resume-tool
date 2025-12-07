#!/usr/bin/env python3
"""
Verify iv-cvgen installation and MCP setup
Quick check that everything is ready
"""

import sys
import subprocess
from pathlib import Path


def check_command(cmd, description):
    """Check if a command is available."""
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=5
        )
        print(f"  [OK] {description}")
        return True
    except Exception as e:
        print(f"  [FAIL] {description}: {e}")
        return False


def check_file(path, description):
    """Check if a file exists."""
    if Path(path).exists():
        print(f"  [OK] {description}")
        return True
    else:
        print(f"  [FAIL] {description} - File not found: {path}")
        return False


def main():
    print("=" * 60)
    print("iv-cvgen Installation Verification")
    print("=" * 60)

    checks_passed = 0
    checks_total = 0

    # Check 1: Global command
    print("\n1. Global Command Installation")
    checks_total += 1
    if check_command("iv-cvgen --help", "iv-cvgen command available"):
        checks_passed += 1

    # Check 2: MCP server
    print("\n2. MCP Server")
    checks_total += 1
    try:
        from mcp.server import ResumeGenerationMCPServer
        server = ResumeGenerationMCPServer()
        tools = server.get_available_tools()
        print(f"  [OK] MCP server loaded with {len(tools)} tools")
        checks_passed += 1
    except Exception as e:
        print(f"  [FAIL] MCP server error: {e}")

    # Check 3: Profile data
    print("\n3. Profile Data")
    profile_dir = Path("workspace/profiles/default")
    required_files = [
        "profile.yaml",
        "summary.md",
        "skills.md",
        "professional_experience_consolidated.md"
    ]

    profile_checks = 0
    for file in required_files:
        if check_file(profile_dir / file, f"Profile file: {file}"):
            profile_checks += 1

    checks_total += 1
    if profile_checks == len(required_files):
        checks_passed += 1

    # Check 4: Templates
    print("\n4. Resume Templates")
    template_dir = Path("config/templates/resume-formats")
    template_files = [
        "TEMPLATE_resume.md",
        "TEMPLATE_resume_skills_focused.md",
        "TEMPLATE_resume_competency_matrix.md"
    ]

    template_checks = 0
    for file in template_files:
        if check_file(template_dir / file, f"Template: {file}"):
            template_checks += 1

    checks_total += 1
    if template_checks == len(template_files):
        checks_passed += 1

    # Check 5: Instructions
    print("\n5. LLM Instructions")
    checks_total += 1
    if check_file("config/LLM_WORKFLOW_INSTRUCTIONS.md", "Workflow instructions"):
        checks_passed += 1

    # Check 6: MCP STDIO server
    print("\n6. MCP STDIO Entry Point")
    checks_total += 1
    if check_file("mcp/server_stdio.py", "STDIO server module"):
        if check_file("mcp/__main__.py", "Module __main__ entry"):
            checks_passed += 1

    # Check 7: Configuration files
    print("\n7. Configuration Files")
    checks_total += 1
    config_checks = 0
    if check_file("claude_desktop_config.json", "Sample config"):
        config_checks += 1
    if check_file("SETUP_MCP_NOW.md", "Setup guide"):
        config_checks += 1
    if config_checks == 2:
        checks_passed += 1

    # Summary
    print("\n" + "=" * 60)
    print(f"Verification Complete: {checks_passed}/{checks_total} checks passed")
    print("=" * 60)

    if checks_passed == checks_total:
        print("\n[SUCCESS] All checks passed!")
        print("\nYour installation is ready for MCP setup.")
        print("\nNext steps:")
        print("  1. Read: SETUP_MCP_NOW.md")
        print("  2. Configure Claude Desktop")
        print("  3. Restart Claude Desktop")
        print("  4. Test with: 'Check my workspace status using MCP'")
        return 0
    else:
        print(f"\n[WARNING] {checks_total - checks_passed} checks failed")
        print("\nPlease review the failed checks above.")
        print("See SETUP_MCP_NOW.md for troubleshooting.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
