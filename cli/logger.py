"""
Enhanced Logging System for ivai CV Processing Tool
Provides structured logging with file and console output.
"""

import logging
import sys
import os
from pathlib import Path
from datetime import datetime
from typing import Optional
import json

from cli.workspace_utils import get_logs_dir

class CVProcessorLogger:
    """Enhanced logger for CV processing operations."""
    
    def __init__(self, log_dir: Optional[str] = None, log_level: str = 'INFO'):
        """
        Initialize the logger.

        Args:
            log_dir: Directory for log files. If None, uses safe user-specific directory.
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        """
        if log_dir:
            self.log_dir = Path(log_dir)
        else:
            # Use utility function to get safe logs directory
            self.log_dir = get_logs_dir()
        
        # Setup main logger
        self.logger = logging.getLogger('cv_processor')
        self.logger.setLevel(getattr(logging, log_level.upper()))
        
        # Clear existing handlers
        self.logger.handlers.clear()
        
        # Setup formatters
        self._setup_formatters()
        
        # Setup handlers
        self._setup_handlers()
        
        # Setup structured logging
        self._setup_structured_logging()
    
    def _setup_formatters(self):
        """Setup log formatters."""
        # Detailed formatter for file logging
        self.detailed_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Simple formatter for console logging
        self.simple_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        
        # JSON formatter for structured logging
        self.json_formatter = JSONFormatter()
    
    def _setup_handlers(self):
        """Setup log handlers."""
        # File handler for detailed logging
        log_file = self.log_dir / f"cv_processing_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(self.detailed_formatter)
        self.logger.addHandler(file_handler)
        
        # Console handler for user output
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(self.simple_formatter)
        self.logger.addHandler(console_handler)
        
        # Error file handler for errors only
        error_file = self.log_dir / f"errors_{datetime.now().strftime('%Y%m%d')}.log"
        error_handler = logging.FileHandler(error_file, encoding='utf-8')
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(self.detailed_formatter)
        self.logger.addHandler(error_handler)
    
    def _setup_structured_logging(self):
        """Setup structured logging for JSON output."""
        # JSON log file for structured data
        json_log_file = self.log_dir / f"cv_processing_{datetime.now().strftime('%Y%m%d')}.json"
        json_handler = logging.FileHandler(json_log_file, encoding='utf-8')
        json_handler.setLevel(logging.INFO)
        json_handler.setFormatter(self.json_formatter)
        self.logger.addHandler(json_handler)
    
    def log_processing_start(self, job_description: str, cv_count: int):
        """Log the start of CV processing."""
        self.logger.info(f"Starting CV processing: {job_description}, {cv_count} CVs")
        self.log_structured('processing_start', {
            'job_description': job_description,
            'cv_count': cv_count,
            'timestamp': datetime.now().isoformat()
        })
    
    def log_cv_completed(self, cv_name: str, score: float, status: str):
        """Log completion of a CV processing."""
        self.logger.info(f"CV processed: {cv_name} - Score: {score}% - Status: {status}")
        self.log_structured('cv_completed', {
            'cv_name': cv_name,
            'score': score,
            'status': status,
            'timestamp': datetime.now().isoformat()
        })
    
    def log_error(self, error: Exception, context: str = ""):
        """Log an error with context."""
        error_msg = f"Error in {context}: {str(error)}" if context else str(error)
        self.logger.error(error_msg, exc_info=True)
        self.log_structured('error', {
            'error_type': type(error).__name__,
            'error_message': str(error),
            'context': context,
            'timestamp': datetime.now().isoformat()
        })
    
    def log_conversion(self, input_file: str, output_file: str, format_type: str, success: bool):
        """Log file conversion operations."""
        status = "successful" if success else "failed"
        self.logger.info(f"File conversion {status}: {input_file} -> {output_file} ({format_type})")
        self.log_structured('conversion', {
            'input_file': input_file,
            'output_file': output_file,
            'format_type': format_type,
            'success': success,
            'timestamp': datetime.now().isoformat()
        })
    
    def log_validation(self, cv_name: str, validation_result: dict):
        """Log CV validation results."""
        passed = validation_result.get('passed', False)
        score = validation_result.get('score', 0)
        issues = validation_result.get('issues', [])
        
        self.logger.info(f"Validation {'passed' if passed else 'failed'} for {cv_name}: {score}% score, {len(issues)} issues")
        self.log_structured('validation', {
            'cv_name': cv_name,
            'passed': passed,
            'score': score,
            'issues_count': len(issues),
            'issues': issues,
            'timestamp': datetime.now().isoformat()
        })
    
    def log_batch_completion(self, stats: dict):
        """Log batch processing completion statistics."""
        self.logger.info(f"Batch processing completed: {stats['successful']}/{stats['total_cvs']} successful, "
                        f"avg score: {stats['average_score']:.1f}%")
        self.log_structured('batch_completion', {
            'total_cvs': stats['total_cvs'],
            'successful': stats['successful'],
            'failed': stats['failed'],
            'success_rate': stats['success_rate'],
            'average_score': stats['average_score'],
            'min_score': stats['min_score'],
            'max_score': stats['max_score'],
            'timestamp': datetime.now().isoformat()
        })
    
    def log_structured(self, event_type: str, data: dict):
        """Log structured data as JSON."""
        log_entry = {
            'event_type': event_type,
            'data': data
        }
        self.logger.info(json.dumps(log_entry))
    
    def get_log_files(self) -> list:
        """Get list of current log files."""
        log_files = []
        for file in self.log_dir.iterdir():
            if file.is_file() and file.suffix in ['.log', '.json']:
                log_files.append({
                    'name': file.name,
                    'path': str(file),
                    'size': file.stat().st_size,
                    'modified': datetime.fromtimestamp(file.stat().st_mtime).isoformat()
                })
        return sorted(log_files, key=lambda x: x['modified'], reverse=True)
    
    def cleanup_old_logs(self, days_to_keep: int = 30):
        """Clean up log files older than specified days."""
        cutoff_time = datetime.now().timestamp() - (days_to_keep * 24 * 60 * 60)
        cleaned_count = 0
        
        for file in self.log_dir.iterdir():
            if file.is_file() and file.stat().st_mtime < cutoff_time:
                try:
                    file.unlink()
                    cleaned_count += 1
                    self.logger.debug(f"Cleaned up old log file: {file.name}")
                except Exception as e:
                    self.logger.warning(f"Failed to clean up {file.name}: {e}")
        
        if cleaned_count > 0:
            self.logger.info(f"Cleaned up {cleaned_count} old log files")
    
    def set_level(self, level: str):
        """Set logging level."""
        self.logger.setLevel(getattr(logging, level.upper()))
        for handler in self.logger.handlers:
            if isinstance(handler, logging.StreamHandler) and handler.stream == sys.stdout:
                handler.setLevel(getattr(logging, level.upper()))

class JSONFormatter(logging.Formatter):
    """Custom formatter for JSON log entries."""
    
    def format(self, record):
        """Format log record as JSON."""
        try:
            # Try to parse as JSON if it's already structured
            if record.getMessage().startswith('{'):
                return record.getMessage()
        except:
            pass
        
        # Create structured log entry
        log_entry = {
            'timestamp': datetime.fromtimestamp(record.created).isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno
        }
        
        # Add exception info if present
        if record.exc_info:
            log_entry['exception'] = self.formatException(record.exc_info)
        
        return json.dumps(log_entry)

class ProcessingLogger:
    """Context manager for processing operations."""
    
    def __init__(self, logger: CVProcessorLogger, operation: str):
        """
        Initialize processing logger.
        
        Args:
            logger: CVProcessorLogger instance
            operation: Name of the operation being logged
        """
        self.logger = logger
        self.operation = operation
        self.start_time = None
    
    def __enter__(self):
        """Enter context and log operation start."""
        self.start_time = datetime.now()
        self.logger.logger.info(f"Starting {self.operation}")
        self.logger.log_structured('operation_start', {
            'operation': self.operation,
            'start_time': self.start_time.isoformat()
        })
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit context and log operation completion."""
        end_time = datetime.now()
        duration = (end_time - self.start_time).total_seconds()
        
        if exc_type is None:
            self.logger.logger.info(f"Completed {self.operation} in {duration:.2f} seconds")
            self.logger.log_structured('operation_complete', {
                'operation': self.operation,
                'duration_seconds': duration,
                'end_time': end_time.isoformat(),
                'success': True
            })
        else:
            self.logger.logger.error(f"Failed {self.operation} after {duration:.2f} seconds: {exc_val}")
            self.logger.log_structured('operation_failed', {
                'operation': self.operation,
                'duration_seconds': duration,
                'end_time': end_time.isoformat(),
                'error_type': exc_type.__name__,
                'error_message': str(exc_val),
                'success': False
            })
        
        return False  # Don't suppress exceptions
