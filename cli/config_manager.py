"""
Configuration Manager for ivai CV Processing Tool
Handles YAML-based configuration with defaults and validation.
"""

import yaml
import os
from pathlib import Path
from typing import Dict, Any, Optional

class ConfigManager:
    """Manages configuration for the CV processing tool."""
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize configuration manager.
        
        Args:
            config_path: Path to configuration file. If None, uses default locations.
        """
        self.config_path = self._find_config_file(config_path)
        self.config = self.load_config()
    
    def _find_config_file(self, config_path: Optional[str]) -> Path:
        """Find configuration file in standard locations."""
        if config_path:
            return Path(config_path)
        
        # Look for config.yaml in current directory, then project root
        current_dir = Path.cwd()
        project_root = Path(__file__).parent.parent
        
        for directory in [current_dir, project_root]:
            config_file = directory / "config.yaml"
            if config_file.exists():
                return config_file
        
        # Return default path if not found
        return project_root / "config.yaml"
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file with defaults."""
        default_config = {
            'workspace': {
                'input_dir': 'workspace/input',
                'output_dir': 'workspace/output',
                'temp_dir': 'workspace/temp',
                'reports_dir': 'workspace/reports'
            },
            'processing': {
                'auto_cleanup': True,
                'validate_outputs': True,
                'generate_pdfs': True,
                'max_concurrent': 1,
                'timeout_seconds': 300
            },
            'scoring': {
                'required_skills_weight': 0.60,
                'preferred_skills_weight': 0.25,
                'experience_weight': 0.10,
                'leadership_weight': 0.05
            },
            'viewer': {
                'host': 'localhost',
                'port': 5000,
                'debug': False,
                'auto_reload': True
            },
            'logging': {
                'level': 'INFO',
                'log_dir': 'logs',
                'max_file_size': '10MB',
                'backup_count': 5
            },
            'conversion': {
                'pandoc_path': 'pandoc',
                'nodejs_path': 'node',
                'npm_path': 'npm'
            },
            'llm': {
                'default_provider': 'cursor',
                'providers': {
                    'cursor': {
                        'command': 'cursor',
                        'args': ['{workspace}'],
                        'context_file': 'cursor_context.md'
                    },
                    'claude': {
                        'command': 'claude',
                        'args': ['{workspace}'],
                        'context_file': 'claude_context.md'
                    },
                    'gemini': {
                        'command': 'gemini',
                        'args': ['{workspace}'],
                        'context_file': 'gemini_context.md'
                    },
                    'codex': {
                        'command': 'codex',
                        'args': ['{workspace}'],
                        'context_file': 'codex_context.md'
                    }
                },
                'timeout_seconds': 3600,
                'check_interval': 10
            }
        }
        
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    user_config = yaml.safe_load(f) or {}
                    return self._merge_configs(default_config, user_config)
            except yaml.YAMLError as e:
                print(f"Warning: Error parsing config file {self.config_path}: {e}")
                print("Using default configuration")
        
        return default_config
    
    def _merge_configs(self, default: Dict[str, Any], user: Dict[str, Any]) -> Dict[str, Any]:
        """Recursively merge user configuration with defaults."""
        result = default.copy()
        
        for key, value in user.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_configs(result[key], value)
            else:
                result[key] = value
        
        return result
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation.
        
        Args:
            key: Configuration key in dot notation (e.g., 'workspace.input_dir')
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any) -> None:
        """
        Set configuration value using dot notation.
        
        Args:
            key: Configuration key in dot notation
            value: Value to set
        """
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    def save_config(self, config_path: Optional[str] = None) -> None:
        """
        Save current configuration to file.
        
        Args:
            config_path: Path to save config. If None, uses current config path.
        """
        save_path = Path(config_path) if config_path else self.config_path
        save_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(save_path, 'w', encoding='utf-8') as f:
            yaml.dump(self.config, f, default_flow_style=False, indent=2)
    
    def get_workspace_path(self, workspace_type: str) -> Path:
        """
        Get workspace directory path.
        
        Args:
            workspace_type: Type of workspace ('input', 'output', 'temp', 'reports')
            
        Returns:
            Path to workspace directory
        """
        workspace_dir = self.get(f'workspace.{workspace_type}_dir')
        return Path(workspace_dir).resolve()
    
    def ensure_workspace_dirs(self) -> None:
        """Ensure all workspace directories exist."""
        workspace_types = ['input', 'output', 'temp', 'reports']
        
        for workspace_type in workspace_types:
            workspace_path = self.get_workspace_path(workspace_type)
            workspace_path.mkdir(parents=True, exist_ok=True)
            
            # Create .gitkeep file to preserve empty directories
            gitkeep_file = workspace_path / '.gitkeep'
            if not gitkeep_file.exists():
                gitkeep_file.touch()
    
    def get_logging_config(self) -> Dict[str, Any]:
        """Get logging configuration."""
        return self.get('logging', {})
    
    def get_processing_config(self) -> Dict[str, Any]:
        """Get processing configuration."""
        return self.get('processing', {})
    
    def get_scoring_config(self) -> Dict[str, Any]:
        """Get scoring configuration."""
        return self.get('scoring', {})
    
    def get_viewer_config(self) -> Dict[str, Any]:
        """Get viewer configuration."""
        return self.get('viewer', {})
    
    def get_llm_config(self) -> Dict[str, Any]:
        """Get LLM configuration."""
        return self.get('llm', {})
    
    def validate_config(self) -> bool:
        """
        Validate current configuration.
        
        Returns:
            True if configuration is valid, False otherwise
        """
        try:
            # Check required workspace directories
            workspace_types = ['input', 'output', 'temp', 'reports']
            for workspace_type in workspace_types:
                if not self.get(f'workspace.{workspace_type}_dir'):
                    print(f"Missing required workspace directory: {workspace_type}")
                    return False
            
            # Check scoring weights sum to 1.0
            scoring_config = self.get_scoring_config()
            total_weight = (
                scoring_config.get('required_skills_weight', 0) +
                scoring_config.get('preferred_skills_weight', 0) +
                scoring_config.get('experience_weight', 0) +
                scoring_config.get('leadership_weight', 0)
            )
            
            if abs(total_weight - 1.0) > 0.001:
                print(f"Scoring weights must sum to 1.0, got {total_weight}")
                return False
            
            # Check processing configuration
            processing_config = self.get_processing_config()
            if processing_config.get('max_concurrent', 1) < 1:
                print("max_concurrent must be at least 1")
                return False
            
            return True
            
        except Exception as e:
            print(f"Configuration validation error: {e}")
            return False
    
    def create_sample_config(self, config_path: Optional[str] = None) -> None:
        """
        Create a sample configuration file.
        
        Args:
            config_path: Path to create sample config. If None, uses default.
        """
        sample_config = {
            'workspace': {
                'input_dir': 'workspace/input',
                'output_dir': 'workspace/output',
                'temp_dir': 'workspace/temp',
                'reports_dir': 'workspace/reports'
            },
            'processing': {
                'auto_cleanup': True,
                'validate_outputs': True,
                'generate_pdfs': True,
                'max_concurrent': 1,
                'timeout_seconds': 300
            },
            'scoring': {
                'required_skills_weight': 0.60,
                'preferred_skills_weight': 0.25,
                'experience_weight': 0.10,
                'leadership_weight': 0.05
            },
            'viewer': {
                'host': 'localhost',
                'port': 5000,
                'debug': False,
                'auto_reload': True
            },
            'logging': {
                'level': 'INFO',
                'log_dir': 'logs',
                'max_file_size': '10MB',
                'backup_count': 5
            },
            'conversion': {
                'pandoc_path': 'pandoc',
                'nodejs_path': 'node',
                'npm_path': 'npm'
            },
            'llm': {
                'default_provider': 'cursor',
                'providers': {
                    'cursor': {
                        'command': 'cursor',
                        'args': ['{workspace}'],
                        'context_file': 'cursor_context.md'
                    },
                    'claude': {
                        'command': 'claude',
                        'args': ['{workspace}'],
                        'context_file': 'claude_context.md'
                    },
                    'gemini': {
                        'command': 'gemini',
                        'args': ['{workspace}'],
                        'context_file': 'gemini_context.md'
                    },
                    'codex': {
                        'command': 'codex',
                        'args': ['{workspace}'],
                        'context_file': 'codex_context.md'
                    }
                },
                'timeout_seconds': 3600,
                'check_interval': 10
            }
        }
        
        save_path = Path(config_path) if config_path else self.config_path
        save_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(save_path, 'w', encoding='utf-8') as f:
            yaml.dump(sample_config, f, default_flow_style=False, indent=2)
        
        print(f"Sample configuration created at: {save_path}")
