"""
LLM Launcher for ivai CV Processing Tool
Handles launching different LLM providers and managing AI agent interactions.
"""

import os
import sys
import subprocess
import json
import time
from pathlib import Path
from typing import Dict, Any, Optional, List
from enum import Enum

from .config_manager import ConfigManager
from .logger import CVProcessorLogger

class LLMProvider(Enum):
    """Supported LLM providers."""
    CURSOR = "cursor"
    CLAUDE = "claude"
    GEMINI = "gemini"
    CODEX = "codex"

class LLMLauncher:
    """Launches and manages LLM interactions for CV processing."""
    
    def __init__(self, config_manager: ConfigManager):
        """
        Initialize LLM launcher.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.logger = CVProcessorLogger()
        self.current_provider = None
        self.workspace_dir = Path.cwd()
    
    def set_provider(self, provider: str) -> bool:
        """
        Set the LLM provider.
        
        Args:
            provider: LLM provider name (cursor, claude, gemini, codex)
            
        Returns:
            True if provider is valid and available, False otherwise
        """
        try:
            self.current_provider = LLMProvider(provider.lower())
            self.logger.logger.info(f"LLM provider set to: {self.current_provider.value}")
            return True
        except ValueError:
            self.logger.logger.error(f"Invalid LLM provider: {provider}")
            return False
    
    def get_available_providers(self) -> List[str]:
        """Get list of available LLM providers."""
        return [provider.value for provider in LLMProvider]
    
    def launch_cv_processing(self, job_description: Path, cv_files: List[Path], 
                           provider: Optional[str] = None) -> Dict[str, Any]:
        """
        Launch CV processing with the specified LLM provider.
        
        Args:
            job_description: Path to job description file
            cv_files: List of CV file paths
            provider: LLM provider (if None, uses current provider)
            
        Returns:
            Dictionary with processing results
        """
        if provider:
            if not self.set_provider(provider):
                return {'error': f'Invalid provider: {provider}'}
        
        if not self.current_provider:
            return {'error': 'No LLM provider selected'}
        
        try:
            # Prepare the workspace
            self._prepare_workspace(job_description, cv_files)
            
            # Launch the appropriate LLM
            result = self._launch_llm()
            
            # Process results
            return self._process_results(result)
            
        except Exception as e:
            self.logger.log_error(e, f"LLM processing with {self.current_provider.value}")
            return {'error': str(e)}
    
    def _prepare_workspace(self, job_description: Path, cv_files: List[Path]):
        """Prepare workspace for LLM processing."""
        self.logger.logger.info("Preparing workspace for LLM processing")
        
        # Ensure workspace directories exist
        self.config.ensure_workspace_dirs()
        
        # Copy files to input directory if not already there
        input_dir = self.config.get_workspace_path('input')
        
        # Copy job description
        if not (input_dir / job_description.name).exists():
            import shutil
            shutil.copy2(job_description, input_dir / job_description.name)
        
        # Copy CV files
        for cv_file in cv_files:
            if not (input_dir / cv_file.name).exists():
                import shutil
                shutil.copy2(cv_file, input_dir / cv_file.name)
        
        self.logger.logger.info(f"Workspace prepared with {len(cv_files)} CV files")
    
    def _launch_llm(self) -> Dict[str, Any]:
        """Launch the selected LLM provider."""
        if self.current_provider == LLMProvider.CURSOR:
            return self._launch_cursor()
        elif self.current_provider == LLMProvider.CLAUDE:
            return self._launch_claude()
        elif self.current_provider == LLMProvider.GEMINI:
            return self._launch_gemini()
        elif self.current_provider == LLMProvider.CODEX:
            return self._launch_codex()
        else:
            raise ValueError(f"Unsupported provider: {self.current_provider}")
    
    def _launch_cursor(self) -> Dict[str, Any]:
        """Launch Cursor with CV processing context."""
        self.logger.logger.info("Launching Cursor for CV processing")
        
        # Create a context file for Cursor
        context_file = self.workspace_dir / "cursor_context.md"
        self._create_cursor_context(context_file)
        
        # Launch Cursor with the workspace
        try:
            # Try different Cursor launch methods
            cursor_commands = [
                ["cursor", str(self.workspace_dir)],
                ["code", str(self.workspace_dir)],  # Fallback to VS Code
                ["open", "-a", "Cursor", str(self.workspace_dir)]  # macOS
            ]
            
            for cmd in cursor_commands:
                try:
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
                    if result.returncode == 0:
                        self.logger.logger.info("Cursor launched successfully")
                        return {'status': 'launched', 'provider': 'cursor'}
                except (subprocess.TimeoutExpired, FileNotFoundError):
                    continue
            
            return {'error': 'Could not launch Cursor. Please ensure it is installed and in PATH.'}
            
        except Exception as e:
            return {'error': f'Failed to launch Cursor: {e}'}
    
    def _launch_claude(self) -> Dict[str, Any]:
        """Launch Claude CLI for CV processing."""
        self.logger.logger.info("Launching Claude CLI for CV processing")
        
        # Create context for Claude
        context_file = self.workspace_dir / "claude_context.md"
        self._create_claude_context(context_file)
        
        # Launch Claude CLI
        try:
            # Try different Claude CLI commands
            claude_commands = [
                ["claude", str(self.workspace_dir)],
                ["claude-cli", str(self.workspace_dir)],
                ["npx", "claude", str(self.workspace_dir)]
            ]
            
            for cmd in claude_commands:
                try:
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
                    if result.returncode == 0:
                        self.logger.logger.info("Claude CLI launched successfully")
                        return {
                            'status': 'launched',
                            'provider': 'claude',
                            'context_file': str(context_file),
                            'command': ' '.join(cmd)
                        }
                except (subprocess.TimeoutExpired, FileNotFoundError):
                    continue
            
            return {
                'error': 'Could not launch Claude CLI. Please ensure it is installed and in PATH.',
                'context_file': str(context_file),
                'suggestion': 'Run: claude ' + str(self.workspace_dir)
            }
            
        except Exception as e:
            return {'error': f'Failed to launch Claude: {e}'}
    
    def _launch_gemini(self) -> Dict[str, Any]:
        """Launch Gemini CLI for CV processing."""
        self.logger.logger.info("Launching Gemini CLI for CV processing")
        
        # Create context for Gemini
        context_file = self.workspace_dir / "gemini_context.md"
        self._create_gemini_context(context_file)
        
        try:
            # Try different Gemini CLI commands
            gemini_commands = [
                ["gemini", str(self.workspace_dir)],
                ["gemini-cli", str(self.workspace_dir)],
                ["google-gemini", str(self.workspace_dir)],
                ["npx", "gemini", str(self.workspace_dir)]
            ]
            
            for cmd in gemini_commands:
                try:
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
                    if result.returncode == 0:
                        self.logger.logger.info("Gemini CLI launched successfully")
                        return {
                            'status': 'launched',
                            'provider': 'gemini',
                            'context_file': str(context_file),
                            'command': ' '.join(cmd)
                        }
                except (subprocess.TimeoutExpired, FileNotFoundError):
                    continue
            
            return {
                'error': 'Could not launch Gemini CLI. Please ensure it is installed and in PATH.',
                'context_file': str(context_file),
                'suggestion': 'Run: gemini ' + str(self.workspace_dir)
            }
            
        except Exception as e:
            return {'error': f'Failed to launch Gemini: {e}'}
    
    def _launch_codex(self) -> Dict[str, Any]:
        """Launch Codex CLI for CV processing."""
        self.logger.logger.info("Launching Codex CLI for CV processing")
        
        # Create context for Codex
        context_file = self.workspace_dir / "codex_context.md"
        self._create_codex_context(context_file)
        
        try:
            # Try different Codex/OpenAI CLI commands
            codex_commands = [
                ["codex", str(self.workspace_dir)],
                ["openai", str(self.workspace_dir)],
                ["openai-cli", str(self.workspace_dir)],
                ["npx", "codex", str(self.workspace_dir)]
            ]
            
            for cmd in codex_commands:
                try:
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
                    if result.returncode == 0:
                        self.logger.logger.info("Codex CLI launched successfully")
                        return {
                            'status': 'launched',
                            'provider': 'codex',
                            'context_file': str(context_file),
                            'command': ' '.join(cmd)
                        }
                except (subprocess.TimeoutExpired, FileNotFoundError):
                    continue
            
            return {
                'error': 'Could not launch Codex CLI. Please ensure it is installed and in PATH.',
                'context_file': str(context_file),
                'suggestion': 'Run: codex ' + str(self.workspace_dir)
            }
            
        except Exception as e:
            return {'error': f'Failed to launch Codex: {e}'}
    
    def _create_cursor_context(self, context_file: Path):
        """Create context file for Cursor."""
        context_content = f"""# ivai CV Processing - Cursor Context

## Instructions for AI Agent

You are working with the ivai CV Processing Tool. Please execute the complete 5-phase workflow as specified in the configuration files.

### Current Workspace: {self.workspace_dir}

### Files to Process:
- Job Description: workspace/input/
- Candidate CVs: workspace/input/

### Workflow Instructions:
1. Read all files in config/ folder completely
2. Execute the 5-phase workflow from config/workflow.md
3. Process all CVs in workspace/input/ against the job description
4. Generate outputs in workspace/output/ and workspace/reports/

### Key Commands:
- Clean workspace: `python3 tools/scripts/cleanup_files.py`
- Convert files: Use tools/scripts/convert_*.py
- Generate PDFs: `python3 tools/scripts/convert_md_to_pdf.py`

### Critical Requirements:
- Follow config/instructions.md for content transformation
- Apply config/validation/checklist.md for quality control
- Use config/templates/ for output formatting
- Generate both MD and PDF outputs

Please start by reading the configuration files and then execute the workflow.
"""
        
        with open(context_file, 'w', encoding='utf-8') as f:
            f.write(context_content)
    
    def _create_claude_context(self, context_file: Path):
        """Create context file for Claude."""
        context_content = f"""# ivai CV Processing - Claude Context

## Task: Execute ivai CV Processing Workflow

I need you to process CVs using the ivai CV Processing Tool. Here's what you need to do:

### Workspace Location: {self.workspace_dir}

### Step 1: Read Configuration
Please read these files completely:
- config/instructions.md
- config/workflow.md  
- config/formatting.md
- config/validation/checklist.md
- config/validation/scoring.md
- config/templates/template-cv.md
- config/templates/template-candidate-summary.md
- config/templates/template-position-summary.md

### Step 2: Execute 5-Phase Workflow
1. **Intake**: Clean workspace and validate input files
2. **Preparation**: Convert files to Markdown format
3. **Transformation**: Process CVs using AI agent workflow
4. **Validation**: Verify against quality checklist
5. **Finalization**: Generate PDFs and reports

### Step 3: Process Files
- Job Description: workspace/input/
- Candidate CVs: workspace/input/
- Output: workspace/output/ (MD + PDF)
- Reports: workspace/reports/

### Key Commands:
```bash
# Clean workspace
python3 tools/scripts/cleanup_files.py

# Convert files (if needed)
python3 tools/scripts/convert_docx_to_md.py input.docx output.md

# Generate PDFs
python3 tools/scripts/convert_md_to_pdf.py input.md output.pdf
```

### Critical Rules:
- Follow all instructions in config/instructions.md
- Apply transformation rules for job relevance
- Validate against checklist before finalization
- Generate professional ivai-branded outputs

Please execute this workflow step by step.
"""
        
        with open(context_file, 'w', encoding='utf-8') as f:
            f.write(context_content)
    
    def _create_gemini_context(self, context_file: Path):
        """Create context file for Gemini."""
        # Similar to Claude but tailored for Gemini
        self._create_claude_context(context_file)
    
    def _create_codex_context(self, context_file: Path):
        """Create context file for Codex."""
        # Similar to Claude but tailored for Codex
        self._create_claude_context(context_file)
    
    def _process_results(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Process LLM launch results."""
        if 'error' in result:
            return result
        
        # Add additional processing logic here
        result['workspace'] = str(self.workspace_dir)
        result['timestamp'] = time.time()
        
        return result
    
    def wait_for_completion(self, timeout: int = 3600) -> Dict[str, Any]:
        """
        Wait for LLM processing to complete.
        
        Args:
            timeout: Maximum time to wait in seconds
            
        Returns:
            Processing results
        """
        self.logger.logger.info(f"Waiting for LLM processing to complete (timeout: {timeout}s)")
        
        start_time = time.time()
        output_dir = self.config.get_workspace_path('output')
        reports_dir = self.config.get_workspace_path('reports')
        
        while time.time() - start_time < timeout:
            # Check if outputs have been generated
            if output_dir.exists() and any(output_dir.iterdir()):
                # Check if reports have been generated
                if reports_dir.exists() and any(reports_dir.iterdir()):
                    self.logger.logger.info("LLM processing completed successfully")
                    return {
                        'status': 'completed',
                        'outputs': list(output_dir.glob('*.md')),
                        'reports': list(reports_dir.glob('*.md'))
                    }
            
            time.sleep(10)  # Check every 10 seconds
        
        return {'status': 'timeout', 'message': 'LLM processing did not complete within timeout'}
    
    def get_processing_status(self) -> Dict[str, Any]:
        """Get current processing status."""
        output_dir = self.config.get_workspace_path('output')
        reports_dir = self.config.get_workspace_path('reports')
        
        status = {
            'provider': self.current_provider.value if self.current_provider else None,
            'workspace': str(self.workspace_dir),
            'outputs': [],
            'reports': []
        }
        
        if output_dir.exists():
            status['outputs'] = [f.name for f in output_dir.glob('*.md')]
        
        if reports_dir.exists():
            status['reports'] = [f.name for f in reports_dir.glob('*.md')]
        
        return status
