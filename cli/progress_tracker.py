"""
Progress Tracker for ivai CV Processing Tool
Provides real-time progress indicators and status updates.
"""

import time
import sys
from typing import Optional, Dict, Any
from datetime import datetime, timedelta

try:
    from tqdm import tqdm
    TQDM_AVAILABLE = True
except ImportError:
    TQDM_AVAILABLE = False

class ProgressTracker:
    """Tracks and displays progress for CV processing operations."""
    
    def __init__(self, total_steps: int, description: str = "Processing", use_tqdm: bool = True):
        """
        Initialize progress tracker.
        
        Args:
            total_steps: Total number of steps to complete
            description: Description of the operation
            use_tqdm: Whether to use tqdm for progress display
        """
        self.total_steps = total_steps
        self.current_step = 0
        self.description = description
        self.start_time = datetime.now()
        self.step_times = []
        self.use_tqdm = use_tqdm and TQDM_AVAILABLE
        
        if self.use_tqdm:
            self.pbar = tqdm(
                total=total_steps, 
                desc=description, 
                unit="step",
                bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}]'
            )
        else:
            self._print_simple_progress()
    
    def update(self, step_name: str, increment: int = 1):
        """
        Update progress with a step name and increment.
        
        Args:
            step_name: Name of the current step
            increment: Number of steps to increment
        """
        self.current_step += increment
        current_time = datetime.now()
        
        if self.current_step > 0:
            self.step_times.append(current_time)
        
        if self.use_tqdm:
            self.pbar.set_description(f"{self.description}: {step_name}")
            self.pbar.update(increment)
        else:
            self._print_simple_progress(step_name)
    
    def complete(self):
        """Mark progress as complete."""
        if self.use_tqdm:
            self.pbar.close()
        
        total_time = datetime.now() - self.start_time
        print(f"\n✅ {self.description} completed in {total_time.total_seconds():.2f} seconds")
    
    def log_result(self, cv_name: str, score: float, status: str):
        """
        Log a processing result.
        
        Args:
            cv_name: Name of the CV
            score: Processing score
            status: Processing status
        """
        if self.use_tqdm:
            tqdm.write(f"✅ {cv_name}: {score}% ({status})")
        else:
            print(f"✅ {cv_name}: {score}% ({status})")
    
    def log_error(self, cv_name: str, error: str):
        """
        Log a processing error.
        
        Args:
            cv_name: Name of the CV
            error: Error message
        """
        if self.use_tqdm:
            tqdm.write(f"❌ {cv_name}: {error}")
        else:
            print(f"❌ {cv_name}: {error}")
    
    def _print_simple_progress(self, step_name: str = ""):
        """Print simple progress without tqdm."""
        percentage = (self.current_step / self.total_steps) * 100 if self.total_steps > 0 else 0
        elapsed = datetime.now() - self.start_time
        
        # Estimate remaining time
        if self.current_step > 0:
            avg_time_per_step = elapsed.total_seconds() / self.current_step
            remaining_steps = self.total_steps - self.current_step
            estimated_remaining = timedelta(seconds=avg_time_per_step * remaining_steps)
        else:
            estimated_remaining = timedelta(seconds=0)
        
        progress_bar = self._create_simple_progress_bar(percentage)
        
        print(f"\r{self.description}: {progress_bar} {percentage:.1f}% "
              f"({self.current_step}/{self.total_steps}) "
              f"[{elapsed.total_seconds():.0f}s<{estimated_remaining.total_seconds():.0f}s] "
              f"{step_name}", end='', flush=True)
    
    def _create_simple_progress_bar(self, percentage: float, width: int = 20) -> str:
        """Create a simple text progress bar."""
        filled = int(width * percentage / 100)
        bar = '█' * filled + '░' * (width - filled)
        return f"[{bar}]"
    
    def get_eta(self) -> Optional[datetime]:
        """Get estimated time of completion."""
        if self.current_step == 0:
            return None
        
        elapsed = datetime.now() - self.start_time
        avg_time_per_step = elapsed.total_seconds() / self.current_step
        remaining_steps = self.total_steps - self.current_step
        estimated_remaining = timedelta(seconds=avg_time_per_step * remaining_steps)
        
        return datetime.now() + estimated_remaining
    
    def get_stats(self) -> Dict[str, Any]:
        """Get current progress statistics."""
        elapsed = datetime.now() - self.start_time
        percentage = (self.current_step / self.total_steps) * 100 if self.total_steps > 0 else 0
        
        stats = {
            'current_step': self.current_step,
            'total_steps': self.total_steps,
            'percentage': percentage,
            'elapsed_seconds': elapsed.total_seconds(),
            'start_time': self.start_time.isoformat()
        }
        
        if self.current_step > 0:
            avg_time_per_step = elapsed.total_seconds() / self.current_step
            remaining_steps = self.total_steps - self.current_step
            estimated_remaining = avg_time_per_step * remaining_steps
            
            stats.update({
                'avg_time_per_step': avg_time_per_step,
                'estimated_remaining_seconds': estimated_remaining,
                'eta': self.get_eta().isoformat() if self.get_eta() else None
            })
        
        return stats

class BatchProgressTracker:
    """Tracks progress for batch operations with multiple CVs."""
    
    def __init__(self, cv_count: int, steps_per_cv: int = 5):
        """
        Initialize batch progress tracker.
        
        Args:
            cv_count: Number of CVs to process
            steps_per_cv: Number of steps per CV
        """
        self.cv_count = cv_count
        self.steps_per_cv = steps_per_cv
        self.total_steps = cv_count * steps_per_cv
        self.current_cv = 0
        self.current_step = 0
        self.start_time = datetime.now()
        self.cv_results = {}
        
        self.main_tracker = ProgressTracker(self.total_steps, "Processing CVs")
    
    def start_cv(self, cv_name: str):
        """Start processing a new CV."""
        self.current_cv += 1
        self.cv_results[cv_name] = {
            'start_time': datetime.now(),
            'status': 'processing',
            'steps_completed': 0
        }
        
        self.main_tracker.update(f"Starting {cv_name} ({self.current_cv}/{self.cv_count})")
    
    def update_cv_step(self, cv_name: str, step_name: str):
        """Update progress for a CV step."""
        if cv_name in self.cv_results:
            self.cv_results[cv_name]['steps_completed'] += 1
            self.cv_results[cv_name]['current_step'] = step_name
        
        self.current_step += 1
        self.main_tracker.update(f"{cv_name}: {step_name}")
    
    def complete_cv(self, cv_name: str, score: float, status: str = "completed"):
        """Mark a CV as completed."""
        if cv_name in self.cv_results:
            self.cv_results[cv_name].update({
                'end_time': datetime.now(),
                'status': status,
                'score': score
            })
        
        self.main_tracker.log_result(cv_name, score, status)
    
    def fail_cv(self, cv_name: str, error: str):
        """Mark a CV as failed."""
        if cv_name in self.cv_results:
            self.cv_results[cv_name].update({
                'end_time': datetime.now(),
                'status': 'failed',
                'error': error
            })
        
        self.main_tracker.log_error(cv_name, error)
    
    def complete(self):
        """Mark batch processing as complete."""
        self.main_tracker.complete()
        
        # Print summary
        successful = sum(1 for r in self.cv_results.values() if r['status'] == 'completed')
        failed = len(self.cv_results) - successful
        
        print(f"\n📊 Batch Processing Summary:")
        print(f"   Total CVs: {self.cv_count}")
        print(f"   Successful: {successful}")
        print(f"   Failed: {failed}")
        print(f"   Success Rate: {(successful/self.cv_count)*100:.1f}%")
        
        if successful > 0:
            scores = [r['score'] for r in self.cv_results.values() if r['status'] == 'completed' and 'score' in r]
            if scores:
                print(f"   Average Score: {sum(scores)/len(scores):.1f}%")
                print(f"   Score Range: {min(scores):.1f}% - {max(scores):.1f}%")
    
    def get_batch_stats(self) -> Dict[str, Any]:
        """Get batch processing statistics."""
        total_time = datetime.now() - self.start_time
        successful = sum(1 for r in self.cv_results.values() if r['status'] == 'completed')
        failed = len(self.cv_results) - successful
        
        stats = {
            'total_cvs': self.cv_count,
            'successful': successful,
            'failed': failed,
            'success_rate': (successful / self.cv_count) * 100 if self.cv_count > 0 else 0,
            'total_time_seconds': total_time.total_seconds(),
            'start_time': self.start_time.isoformat(),
            'cv_results': self.cv_results
        }
        
        if successful > 0:
            scores = [r['score'] for r in self.cv_results.values() if r['status'] == 'completed' and 'score' in r]
            if scores:
                stats.update({
                    'average_score': sum(scores) / len(scores),
                    'min_score': min(scores),
                    'max_score': max(scores)
                })
        
        return stats

class SimpleProgressTracker:
    """Simple progress tracker without external dependencies."""
    
    def __init__(self, total_steps: int, description: str = "Processing"):
        """Initialize simple progress tracker."""
        self.total_steps = total_steps
        self.current_step = 0
        self.description = description
        self.start_time = datetime.now()
    
    def update(self, step_name: str, increment: int = 1):
        """Update progress."""
        self.current_step += increment
        percentage = (self.current_step / self.total_steps) * 100 if self.total_steps > 0 else 0
        elapsed = datetime.now() - self.start_time
        
        print(f"\r{self.description}: {percentage:.1f}% ({self.current_step}/{self.total_steps}) "
              f"- {step_name} [{elapsed.total_seconds():.0f}s]", end='', flush=True)
    
    def complete(self):
        """Mark as complete."""
        total_time = datetime.now() - self.start_time
        print(f"\n✅ {self.description} completed in {total_time.total_seconds():.2f} seconds")
    
    def log_result(self, cv_name: str, score: float, status: str):
        """Log result."""
        print(f"\n✅ {cv_name}: {score}% ({status})")
    
    def log_error(self, cv_name: str, error: str):
        """Log error."""
        print(f"\n❌ {cv_name}: {error}")
