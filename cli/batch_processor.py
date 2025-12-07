"""
Personalized Resume Processor for Personalized Resume Generation Tool
Handles single-person resume processing with personalized job matching and optimization.
"""

import asyncio
import concurrent.futures
import subprocess
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional
import time

from .config_manager import ConfigManager
from .logger import CVProcessorLogger
from .llm_launcher import LLMLauncher

class PersonalizedResumeProcessor:
    """Handles personalized resume processing with job-specific optimization."""
    
    def __init__(self, config_manager: ConfigManager):
        """
        Initialize personalized resume processor.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.logger = CVProcessorLogger()
        self.max_workers = config_manager.get('processing.max_concurrent', 1)
        self.timeout = config_manager.get('processing.timeout_seconds', 300)
        self.llm_launcher = LLMLauncher(config_manager)
    
    def process_personalized_resume(self, job_description: Path, personal_cv: Path, progress_tracker=None) -> Dict[str, Any]:
        """
        Process a single personal CV against a job description for personalized resume generation.
        
        Args:
            job_description: Path to job description file
            personal_cv: Path to personal CV file
            progress_tracker: Optional progress tracker instance
            
        Returns:
            Dictionary with processing results for the personalized resume
        """
        results = {}
        
        # Ensure workspace directories exist
        self.config.ensure_workspace_dirs()
        
        try:
            if progress_tracker:
                progress_tracker.update(f"Starting personalized resume generation for {personal_cv.name}", 1)
            
            # Process the personal CV
            result = self._process_single_cv(
                job_description, 
                personal_cv, 
                progress_tracker
            )
            results[personal_cv.name] = result
            
            if progress_tracker:
                progress_tracker.update(f"Completed personalized resume generation for {personal_cv.name}", 4)
                
        except Exception as e:
            error_msg = f"Error processing {personal_cv.name}: {str(e)}"
            self.logger.logger.error(error_msg)
            results[personal_cv.name] = {'error': str(e)}
            
            if progress_tracker:
                progress_tracker.update(f"Failed personalized resume generation for {personal_cv.name}", 5)
        
        return results
    
    def process_with_llm(self, job_description: Path, personal_cv: Path, 
                        provider: str = None, wait_for_completion: bool = True) -> Dict[str, Any]:
        """
        Process personal CV using LLM provider for personalized resume generation.
        
        Args:
            job_description: Path to job description file
            personal_cv: Path to personal CV file (single file)
            provider: LLM provider (cursor, claude, gemini, codex)
            wait_for_completion: Whether to wait for LLM processing to complete
            
        Returns:
            Dictionary with processing results
        """
        try:
            # Set default provider if none specified
            if not provider:
                provider = self.config.get('llm.default_provider', 'cursor')
            
            self.logger.logger.info(f"Starting LLM processing with provider: {provider}")
            
            # Launch LLM processing
            result = self.llm_launcher.launch_cv_processing(
                job_description, [personal_cv], provider
            )
            
            if 'error' in result:
                return result
            
            self.logger.logger.info(f"LLM launched successfully: {result}")
            
            # Wait for completion if requested
            if wait_for_completion:
                self.logger.logger.info("Waiting for LLM processing to complete...")
                completion_result = self.llm_launcher.wait_for_completion(
                    timeout=self.config.get('llm.timeout_seconds', 3600)
                )
                
                if completion_result['status'] == 'completed':
                    self.logger.logger.info("LLM processing completed successfully")
                    return {
                        'status': 'completed',
                        'provider': provider,
                        'outputs': completion_result.get('outputs', []),
                        'reports': completion_result.get('reports', [])
                    }
                else:
                    return {
                        'status': 'timeout',
                        'provider': provider,
                        'message': 'LLM processing did not complete within timeout'
                    }
            else:
                return {
                    'status': 'launched',
                    'provider': provider,
                    'message': 'LLM launched. Processing in progress...'
                }
                
        except Exception as e:
            self.logger.log_error(e, f"LLM processing with {provider}")
            return {'error': str(e)}
    
    def _process_single_cv(self, job_description: Path, cv_file: Path, progress_tracker=None) -> Dict[str, Any]:
        """
        Process a single CV file.
        
        Args:
            job_description: Path to job description file
            cv_file: Path to CV file
            progress_tracker: Optional progress tracker instance
            
        Returns:
            Dictionary with processing results
        """
        try:
            if progress_tracker:
                progress_tracker.update(f"Starting {cv_file.name}", 1)
            
            # Step 1: Convert CV to markdown if needed
            md_file = self._convert_to_markdown(cv_file)
            if progress_tracker:
                progress_tracker.update(f"Converted {cv_file.name}", 1)
            
            # Step 2: Process with AI agent (simulated for now)
            processed_cv = self._process_with_ai_agent(job_description, md_file)
            if progress_tracker:
                progress_tracker.update(f"Processed {cv_file.name}", 1)
            
            # Step 3: Validate output
            validation_result = self._validate_cv(processed_cv)
            if progress_tracker:
                progress_tracker.update(f"Validated {cv_file.name}", 1)
            
            # Step 4: Generate PDF
            pdf_file = self._generate_pdf(processed_cv)
            if progress_tracker:
                progress_tracker.update(f"Generated PDF for {cv_file.name}", 1)
            
            return {
                'status': 'completed',
                'score': validation_result.get('score', 0),
                'md_file': str(processed_cv),
                'pdf_file': str(pdf_file),
                'validation': validation_result
            }
            
        except Exception as e:
            self.logger.logger.error(f"Error processing {cv_file.name}: {str(e)}")
            return {'error': str(e)}
    
    def _convert_to_markdown(self, cv_file: Path) -> Path:
        """
        Convert CV file to markdown format.
        
        Args:
            cv_file: Path to CV file
            
        Returns:
            Path to converted markdown file
        """
        temp_dir = self.config.get_workspace_path('temp')
        md_file = temp_dir / f"{cv_file.stem}.md"
        
        # Determine conversion script based on file extension
        file_ext = cv_file.suffix.lower()
        
        if file_ext == '.docx':
            script_path = Path(__file__).parent.parent / 'tools' / 'scripts' / 'convert_docx_to_md.py'
        elif file_ext == '.pdf':
            script_path = Path(__file__).parent.parent / 'tools' / 'scripts' / 'convert_pdf_to_md.py'
        elif file_ext == '.txt':
            script_path = Path(__file__).parent.parent / 'tools' / 'scripts' / 'convert_txt_to_md.py'
        elif file_ext == '.md':
            # Already markdown, just copy
            import shutil
            shutil.copy2(cv_file, md_file)
            return md_file
        else:
            raise ValueError(f"Unsupported file format: {file_ext}")
        
        # Run conversion script
        cmd = [sys.executable, str(script_path), str(cv_file), str(md_file)]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            raise RuntimeError(f"Conversion failed: {result.stderr}")
        
        return md_file
    
    def _process_with_ai_agent(self, job_description: Path, cv_file: Path) -> Path:
        """
        Process CV with AI agent (placeholder for actual AI processing).
        
        Args:
            job_description: Path to job description file
            cv_file: Path to CV markdown file
            
        Returns:
            Path to processed CV file
        """
        # This is a placeholder for the actual AI processing
        # In a real implementation, this would call the AI agent workflow
        
        output_dir = self.config.get_workspace_path('output')
        processed_file = output_dir / f"{cv_file.stem}_processed.md"
        
        # For now, just copy the file as a placeholder
        import shutil
        shutil.copy2(cv_file, processed_file)
        
        # Simulate processing time
        time.sleep(1)
        
        return processed_file
    
    def _validate_cv(self, cv_file: Path) -> Dict[str, Any]:
        """
        Validate processed CV against quality standards.
        
        Args:
            cv_file: Path to processed CV file
            
        Returns:
            Validation results
        """
        # This is a placeholder for actual validation
        # In a real implementation, this would run the validation checklist
        
        validation_result = {
            'score': 85,  # Placeholder score
            'issues': [],
            'warnings': [],
            'passed': True
        }
        
        # Simulate validation time
        time.sleep(0.5)
        
        return validation_result
    
    def _generate_pdf(self, cv_file: Path) -> Path:
        """
        Generate PDF from processed CV.
        
        Args:
            cv_file: Path to processed CV markdown file
            
        Returns:
            Path to generated PDF file
        """
        output_dir = self.config.get_workspace_path('output')
        pdf_file = output_dir / f"{cv_file.stem}.pdf"
        
        # Run PDF conversion script
        script_path = Path(__file__).parent.parent / 'tools' / 'scripts' / 'convert_md_to_pdf.py'
        cmd = [sys.executable, str(script_path), str(cv_file), str(pdf_file)]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            raise RuntimeError(f"PDF generation failed: {result.stderr}")
        
        return pdf_file
    
    def get_processing_stats(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get processing statistics from results.
        
        Args:
            results: Processing results dictionary
            
        Returns:
            Statistics dictionary
        """
        total_cvs = len(results)
        successful = sum(1 for r in results.values() if 'error' not in r)
        failed = total_cvs - successful
        
        scores = [r.get('score', 0) for r in results.values() if 'error' not in r and 'score' in r]
        avg_score = sum(scores) / len(scores) if scores else 0
        
        return {
            'total_cvs': total_cvs,
            'successful': successful,
            'failed': failed,
            'success_rate': (successful / total_cvs * 100) if total_cvs > 0 else 0,
            'average_score': avg_score,
            'min_score': min(scores) if scores else 0,
            'max_score': max(scores) if scores else 0
        }
    
    def cleanup_temp_files(self) -> None:
        """Clean up temporary files from processing."""
        temp_dir = self.config.get_workspace_path('temp')
        
        if temp_dir.exists():
            for file in temp_dir.iterdir():
                if file.is_file() and file.name != '.gitkeep':
                    try:
                        file.unlink()
                        self.logger.logger.debug(f"Cleaned up temp file: {file.name}")
                    except Exception as e:
                        self.logger.logger.warning(f"Failed to clean up {file.name}: {e}")
    
    def estimate_processing_time(self, cv_count: int) -> int:
        """
        Estimate processing time for given number of CVs.
        
        Args:
            cv_count: Number of CVs to process
            
        Returns:
            Estimated time in seconds
        """
        # Rough estimates based on processing steps
        time_per_cv = 30  # 30 seconds per CV (conversion + AI processing + validation + PDF)
        
        if self.max_workers > 1:
            # Parallel processing reduces total time
            estimated_time = (cv_count * time_per_cv) / self.max_workers
        else:
            estimated_time = cv_count * time_per_cv
        
        return int(estimated_time)
