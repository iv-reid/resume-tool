"""
Job Search Configuration Management
Handles reading and validation of job_search.yaml configuration file.
"""

from pathlib import Path
from typing import Dict, Any, List, Optional
import yaml

from cli.logger import CVProcessorLogger


class JobSearchConfig:
    """
    Configuration manager for job search settings.
    
    Loads and validates job_search.yaml from config directory.
    """

    def __init__(self, config_file: Optional[Path] = None):
        """
        Initialize config manager.
        
        Args:
            config_file: Path to config file. If None, uses default location.
        """
        if config_file is None:
            # Default to config/job_search.yaml
            self.config_file = Path(__file__).parent.parent.parent / "config" / "job_search.yaml"
        else:
            self.config_file = config_file
        
        self.logger = CVProcessorLogger()
        self.config: Dict[str, Any] = {}
        self.load()

    def load(self):
        """Load configuration from YAML file."""
        try:
            if not self.config_file.exists():
                self.logger.logger.warning(f"Config file not found: {self.config_file}, using defaults")
                self.config = self._get_default_config()
                return
            
            with open(self.config_file, 'r') as f:
                self.config = yaml.safe_load(f) or {}
            
            # Validate and merge with defaults
            default_config = self._get_default_config()
            for key in default_config:
                if key not in self.config:
                    self.config[key] = default_config[key]
            
            self.logger.logger.info(f"Loaded job search config from {self.config_file}")
            
        except Exception as e:
            self.logger.logger.error(f"Error loading config: {e}, using defaults")
            self.config = self._get_default_config()

    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration values."""
        return {
            'api_keys': {
                'adzuna_app_id': '',
                'adzuna_api_key': ''
            },
            'defaults': {
                'sources': ['remotive_api'],
                'limit': 50,
                'output_dir': 'workspace/job_searches'
            },
            'rss_feeds': [
                {
                    'name': 'WeWorkRemotely',
                    'url': 'https://weworkremotely.com/categories/remote-programming-jobs.rss',
                    'tags': ['remote', 'programming']
                },
                {
                    'name': 'RemoteOK',
                    'url': 'https://remoteok.com/remote-jobs.rss',
                    'tags': ['remote']
                }
            ],
            'rate_limits': {
                'remotive': 10,
                'adzuna': 60,
                'rss': 5
            },
            'capture': {
                'timeout': 30,
                'retry_count': 1,
                'user_agent': 'Mozilla/5.0 (compatible; JobSearchBot/1.0)',
                'linkedin_warning': True
            }
        }

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by key (supports dot notation).
        
        Args:
            key: Configuration key (e.g., 'api_keys.adzuna_app_id')
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value

    def get_api_key(self, provider: str) -> Optional[str]:
        """
        Get API key for a specific provider.
        
        Args:
            provider: Provider name (e.g., 'adzuna')
            
        Returns:
            API key or None if not found
        """
        api_keys = self.config.get('api_keys', {})
        
        if provider.lower() == 'adzuna':
            # Try both app_id and api_key, return whichever is set
            app_id = api_keys.get('adzuna_app_id') or api_keys.get('app_id')
            api_key = api_keys.get('adzuna_api_key') or api_keys.get('api_key')
            # Return as tuple for Adzuna which needs both
            if app_id and api_key:
                return (app_id, api_key)
        
        return api_keys.get(f'{provider}_api_key') or api_keys.get('api_key')

    def get_defaults(self) -> Dict[str, Any]:
        """Get default search settings."""
        return self.config.get('defaults', {})

    def get_rss_feeds(self) -> List[Dict[str, Any]]:
        """Get configured RSS feed list."""
        return self.config.get('rss_feeds', [])

    def get_rate_limit(self, source: str) -> int:
        """
        Get rate limit for a source (requests per minute).
        
        Args:
            source: Source name
            
        Returns:
            Rate limit in requests per minute
        """
        rate_limits = self.config.get('rate_limits', {})
        return rate_limits.get(source.lower(), 60)

    def get_capture_settings(self) -> Dict[str, Any]:
        """Get capture settings."""
        return self.config.get('capture', {})

    def validate(self) -> bool:
        """
        Validate configuration.
        
        Returns:
            True if valid, False otherwise
        """
        try:
            # Check required sections
            required_sections = ['api_keys', 'defaults', 'rss_feeds', 'rate_limits', 'capture']
            for section in required_sections:
                if section not in self.config:
                    self.logger.logger.error(f"Missing required config section: {section}")
                    return False
            
            # Check defaults structure
            defaults = self.config['defaults']
            if 'sources' not in defaults or 'limit' not in defaults:
                self.logger.logger.error("Invalid defaults section")
                return False
            
            # Check capture settings
            capture = self.config['capture']
            if 'timeout' not in capture or 'retry_count' not in capture:
                self.logger.logger.error("Invalid capture settings")
                return False
            
            return True
            
        except Exception as e:
            self.logger.logger.error(f"Config validation failed: {e}")
            return False

