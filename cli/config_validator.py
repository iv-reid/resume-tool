"""
Configuration Validator for ivai CV Processing Tool
Validates configuration files against JSON schema.
"""

import yaml
import json
from pathlib import Path
from typing import Dict, Any, List, Optional

try:
    from jsonschema import validate, ValidationError, Draft7Validator
    JSONSCHEMA_AVAILABLE = True
except ImportError:
    JSONSCHEMA_AVAILABLE = False

class ConfigValidator:
    """Validates configuration files against schema."""
    
    def __init__(self):
        """Initialize configuration validator."""
        if not JSONSCHEMA_AVAILABLE:
            raise ImportError("jsonschema is required for configuration validation. Install with: pip install jsonschema")
        
        self.schema = self._get_config_schema()
        self.validator = Draft7Validator(self.schema)
    
    def _get_config_schema(self) -> Dict[str, Any]:
        """Get JSON schema for configuration validation."""
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "properties": {
                "workspace": {
                    "type": "object",
                    "properties": {
                        "input_dir": {
                            "type": "string",
                            "minLength": 1
                        },
                        "output_dir": {
                            "type": "string",
                            "minLength": 1
                        },
                        "temp_dir": {
                            "type": "string",
                            "minLength": 1
                        },
                        "reports_dir": {
                            "type": "string",
                            "minLength": 1
                        }
                    },
                    "required": ["input_dir", "output_dir", "temp_dir", "reports_dir"],
                    "additionalProperties": False
                },
                "processing": {
                    "type": "object",
                    "properties": {
                        "auto_cleanup": {
                            "type": "boolean"
                        },
                        "validate_outputs": {
                            "type": "boolean"
                        },
                        "generate_pdfs": {
                            "type": "boolean"
                        },
                        "max_concurrent": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 10
                        },
                        "timeout_seconds": {
                            "type": "integer",
                            "minimum": 30,
                            "maximum": 3600
                        }
                    },
                    "required": ["auto_cleanup", "validate_outputs", "generate_pdfs", "max_concurrent", "timeout_seconds"],
                    "additionalProperties": False
                },
                "scoring": {
                    "type": "object",
                    "properties": {
                        "required_skills_weight": {
                            "type": "number",
                            "minimum": 0,
                            "maximum": 1
                        },
                        "preferred_skills_weight": {
                            "type": "number",
                            "minimum": 0,
                            "maximum": 1
                        },
                        "experience_weight": {
                            "type": "number",
                            "minimum": 0,
                            "maximum": 1
                        },
                        "leadership_weight": {
                            "type": "number",
                            "minimum": 0,
                            "maximum": 1
                        }
                    },
                    "required": ["required_skills_weight", "preferred_skills_weight", "experience_weight", "leadership_weight"],
                    "additionalProperties": False
                },
                "viewer": {
                    "type": "object",
                    "properties": {
                        "host": {
                            "type": "string",
                            "minLength": 1
                        },
                        "port": {
                            "type": "integer",
                            "minimum": 1024,
                            "maximum": 65535
                        },
                        "debug": {
                            "type": "boolean"
                        },
                        "auto_reload": {
                            "type": "boolean"
                        }
                    },
                    "required": ["host", "port", "debug", "auto_reload"],
                    "additionalProperties": False
                },
                "logging": {
                    "type": "object",
                    "properties": {
                        "level": {
                            "type": "string",
                            "enum": ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
                        },
                        "log_dir": {
                            "type": "string",
                            "minLength": 1
                        },
                        "max_file_size": {
                            "type": "string",
                            "pattern": "^\\d+[KMGT]?B$"
                        },
                        "backup_count": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 100
                        }
                    },
                    "required": ["level", "log_dir", "max_file_size", "backup_count"],
                    "additionalProperties": False
                },
                "conversion": {
                    "type": "object",
                    "properties": {
                        "pandoc_path": {
                            "type": "string",
                            "minLength": 1
                        },
                        "nodejs_path": {
                            "type": "string",
                            "minLength": 1
                        },
                        "npm_path": {
                            "type": "string",
                            "minLength": 1
                        }
                    },
                    "required": ["pandoc_path", "nodejs_path", "npm_path"],
                    "additionalProperties": False
                },
                "llm": {
                    "type": "object",
                    "properties": {
                        "default_provider": {
                            "type": "string",
                            "enum": ["cursor", "claude", "gemini", "codex"]
                        },
                        "providers": {
                            "type": "object",
                            "properties": {
                                "cursor": {"type": "object"},
                                "claude": {"type": "object"},
                                "gemini": {"type": "object"},
                                "codex": {"type": "object"}
                            }
                        },
                        "timeout_seconds": {
                            "type": "integer",
                            "minimum": 60,
                            "maximum": 7200
                        },
                        "check_interval": {
                            "type": "integer",
                            "minimum": 5,
                            "maximum": 60
                        }
                    },
                    "required": ["default_provider", "providers", "timeout_seconds", "check_interval"],
                    "additionalProperties": False
                }
            },
            "required": ["workspace", "processing", "scoring", "viewer", "logging", "conversion", "llm"],
            "additionalProperties": False
        }
    
    def validate_config(self, config_path: str) -> bool:
        """
        Validate configuration file.
        
        Args:
            config_path: Path to configuration file
            
        Returns:
            True if configuration is valid, False otherwise
        """
        try:
            config_path = Path(config_path)
            
            if not config_path.exists():
                print(f"Configuration file not found: {config_path}")
                return False
            
            # Load configuration
            with open(config_path, 'r', encoding='utf-8') as f:
                if config_path.suffix.lower() == '.json':
                    config = json.load(f)
                else:
                    config = yaml.safe_load(f)
            
            # Validate against schema
            validate(instance=config, schema=self.schema)
            
            # Additional custom validations
            if not self._validate_scoring_weights(config.get('scoring', {})):
                return False
            
            if not self._validate_workspace_paths(config.get('workspace', {})):
                return False
            
            print("✅ Configuration validation passed")
            return True
            
        except ValidationError as e:
            print(f"❌ Configuration validation failed:")
            print(f"   {e.message}")
            if e.path:
                print(f"   Path: {' -> '.join(str(p) for p in e.path)}")
            return False
        except yaml.YAMLError as e:
            print(f"❌ YAML parsing error: {e}")
            return False
        except json.JSONDecodeError as e:
            print(f"❌ JSON parsing error: {e}")
            return False
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            return False
    
    def _validate_scoring_weights(self, scoring_config: Dict[str, Any]) -> bool:
        """Validate that scoring weights sum to 1.0."""
        weights = [
            scoring_config.get('required_skills_weight', 0),
            scoring_config.get('preferred_skills_weight', 0),
            scoring_config.get('experience_weight', 0),
            scoring_config.get('leadership_weight', 0)
        ]
        
        total_weight = sum(weights)
        
        if abs(total_weight - 1.0) > 0.001:
            print(f"❌ Scoring weights must sum to 1.0, got {total_weight}")
            return False
        
        return True
    
    def _validate_workspace_paths(self, workspace_config: Dict[str, Any]) -> bool:
        """Validate workspace directory paths."""
        required_dirs = ['input_dir', 'output_dir', 'temp_dir', 'reports_dir']
        
        for dir_key in required_dirs:
            dir_path = workspace_config.get(dir_key)
            if not dir_path:
                print(f"❌ Missing required workspace directory: {dir_key}")
                return False
            
            # Check if path is valid
            try:
                Path(dir_path).resolve()
            except Exception as e:
                print(f"❌ Invalid path for {dir_key}: {dir_path} - {e}")
                return False
        
        return True
    
    def get_validation_errors(self, config_path: str) -> List[str]:
        """
        Get detailed validation errors.
        
        Args:
            config_path: Path to configuration file
            
        Returns:
            List of validation error messages
        """
        errors = []
        
        try:
            config_path = Path(config_path)
            
            if not config_path.exists():
                errors.append(f"Configuration file not found: {config_path}")
                return errors
            
            # Load configuration
            with open(config_path, 'r', encoding='utf-8') as f:
                if config_path.suffix.lower() == '.json':
                    config = json.load(f)
                else:
                    config = yaml.safe_load(f)
            
            # Validate against schema
            for error in self.validator.iter_errors(config):
                error_msg = f"{error.message}"
                if error.path:
                    error_msg += f" (Path: {' -> '.join(str(p) for p in error.path)})"
                errors.append(error_msg)
            
            # Additional custom validations
            if not self._validate_scoring_weights(config.get('scoring', {})):
                errors.append("Scoring weights must sum to 1.0")
            
            if not self._validate_workspace_paths(config.get('workspace', {})):
                errors.append("Invalid workspace directory paths")
            
        except Exception as e:
            errors.append(f"Error validating configuration: {e}")
        
        return errors
    
    def create_sample_config(self, config_path: str) -> None:
        """
        Create a sample configuration file.
        
        Args:
            config_path: Path to create sample config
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
        
        config_path = Path(config_path)
        config_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(config_path, 'w', encoding='utf-8') as f:
            if config_path.suffix.lower() == '.json':
                json.dump(sample_config, f, indent=2)
            else:
                yaml.dump(sample_config, f, default_flow_style=False, indent=2)
        
        print(f"Sample configuration created at: {config_path}")
    
    def validate_and_fix(self, config_path: str) -> bool:
        """
        Validate configuration and attempt to fix common issues.
        
        Args:
            config_path: Path to configuration file
            
        Returns:
            True if configuration is valid after fixes, False otherwise
        """
        config_path = Path(config_path)
        
        if not config_path.exists():
            print(f"Configuration file not found: {config_path}")
            print("Creating sample configuration...")
            self.create_sample_config(config_path)
            return True
        
        # Load configuration
        with open(config_path, 'r', encoding='utf-8') as f:
            if config_path.suffix.lower() == '.json':
                config = json.load(f)
            else:
                config = yaml.safe_load(f)
        
        # Attempt to fix common issues
        fixed = False
        
        # Fix scoring weights if they don't sum to 1.0
        if 'scoring' in config:
            weights = [
                config['scoring'].get('required_skills_weight', 0.6),
                config['scoring'].get('preferred_skills_weight', 0.25),
                config['scoring'].get('experience_weight', 0.1),
                config['scoring'].get('leadership_weight', 0.05)
            ]
            
            total_weight = sum(weights)
            if abs(total_weight - 1.0) > 0.001:
                # Normalize weights
                config['scoring']['required_skills_weight'] = weights[0] / total_weight
                config['scoring']['preferred_skills_weight'] = weights[1] / total_weight
                config['scoring']['experience_weight'] = weights[2] / total_weight
                config['scoring']['leadership_weight'] = weights[3] / total_weight
                fixed = True
                print("Fixed scoring weights to sum to 1.0")
        
        # Save fixed configuration
        if fixed:
            with open(config_path, 'w', encoding='utf-8') as f:
                if config_path.suffix.lower() == '.json':
                    json.dump(config, f, indent=2)
                else:
                    yaml.dump(config, f, default_flow_style=False, indent=2)
            print(f"Fixed configuration saved to: {config_path}")
        
        # Validate again
        return self.validate_config(config_path)
