"""
Personal Profile Manager for Personalized Resume Generation Tool
Handles personal profile data storage, management, and analysis.
"""

import json
import yaml
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
import hashlib

from .config_manager import ConfigManager
from .logger import CVProcessorLogger
from .workspace_utils import get_workspace_dir

class PersonalProfileManager:
    """Manages personal profile data and preferences for resume generation."""
    
    def __init__(self, config_manager: ConfigManager):
        """
        Initialize personal profile manager.

        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.logger = CVProcessorLogger()
        # Use safe workspace directory
        self.profiles_dir = get_workspace_dir("profiles")
        self.profiles_dir.mkdir(parents=True, exist_ok=True)
    
    def create_profile(self, personal_cv_path: Path, profile_name: str = None) -> str:
        """
        Create a new personal profile from CV data.
        
        Args:
            personal_cv_path: Path to personal CV file
            profile_name: Optional custom profile name
            
        Returns:
            Profile ID for the created profile
        """
        try:
            # Generate profile ID
            profile_id = self._generate_profile_id(personal_cv_path)
            
            # Extract basic information from CV
            profile_data = self._extract_profile_data(personal_cv_path)
            
            # Add metadata
            profile_data.update({
                'profile_id': profile_id,
                'profile_name': profile_name or f"Profile_{profile_id[:8]}",
                'created_at': datetime.now().isoformat(),
                'last_updated': datetime.now().isoformat(),
                'source_cv': str(personal_cv_path),
                'application_history': [],
                'preferences': {
                    'target_industries': [],
                    'preferred_roles': [],
                    'salary_expectations': None,
                    'location_preferences': [],
                    'remote_preference': None,
                    'company_size_preference': None,
                    'personal_branding_keywords': []
                }
            })
            
            # Save profile
            profile_file = self.profiles_dir / f"{profile_id}.json"
            with open(profile_file, 'w') as f:
                json.dump(profile_data, f, indent=2)
            
            self.logger.logger.info(f"Created personal profile: {profile_id}")
            return profile_id
            
        except Exception as e:
            self.logger.logger.error(f"Error creating profile: {str(e)}")
            raise
    
    def get_profile(self, profile_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve personal profile data.
        
        Args:
            profile_id: Profile ID to retrieve
            
        Returns:
            Profile data dictionary or None if not found
        """
        try:
            profile_file = self.profiles_dir / f"{profile_id}.json"
            if not profile_file.exists():
                return None
            
            with open(profile_file, 'r') as f:
                return json.load(f)
                
        except Exception as e:
            self.logger.logger.error(f"Error retrieving profile {profile_id}: {str(e)}")
            return None
    
    def update_profile(self, profile_id: str, updates: Dict[str, Any]) -> bool:
        """
        Update personal profile data.
        
        Args:
            profile_id: Profile ID to update
            updates: Dictionary of updates to apply
            
        Returns:
            True if successful, False otherwise
        """
        try:
            profile_data = self.get_profile(profile_id)
            if not profile_data:
                return False
            
            # Apply updates
            profile_data.update(updates)
            profile_data['last_updated'] = datetime.now().isoformat()
            
            # Save updated profile
            profile_file = self.profiles_dir / f"{profile_id}.json"
            with open(profile_file, 'w') as f:
                json.dump(profile_data, f, indent=2)
            
            self.logger.logger.info(f"Updated personal profile: {profile_id}")
            return True
            
        except Exception as e:
            self.logger.logger.error(f"Error updating profile {profile_id}: {str(e)}")
            return False
    
    def add_application_record(self, profile_id: str, job_description: str, 
                             company: str, position: str, application_date: str = None) -> bool:
        """
        Add application record to personal profile.
        
        Args:
            profile_id: Profile ID
            job_description: Job description text
            company: Company name
            position: Position title
            application_date: Application date (defaults to now)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            application_record = {
                'company': company,
                'position': position,
                'job_description': job_description,
                'application_date': application_date or datetime.now().isoformat(),
                'status': 'applied',
                'resume_version': None,
                'interview_date': None,
                'outcome': None,
                'notes': ''
            }
            
            profile_data = self.get_profile(profile_id)
            if not profile_data:
                return False
            
            profile_data['application_history'].append(application_record)
            
            return self.update_profile(profile_id, {'application_history': profile_data['application_history']})
            
        except Exception as e:
            self.logger.logger.error(f"Error adding application record: {str(e)}")
            return False
    
    def get_application_history(self, profile_id: str) -> List[Dict[str, Any]]:
        """
        Get application history for a profile.
        
        Args:
            profile_id: Profile ID
            
        Returns:
            List of application records
        """
        profile_data = self.get_profile(profile_id)
        if not profile_data:
            return []
        
        return profile_data.get('application_history', [])
    
    def update_preferences(self, profile_id: str, preferences: Dict[str, Any]) -> bool:
        """
        Update personal preferences.
        
        Args:
            profile_id: Profile ID
            preferences: Dictionary of preference updates
            
        Returns:
            True if successful, False otherwise
        """
        try:
            profile_data = self.get_profile(profile_id)
            if not profile_data:
                return False
            
            # Merge preferences
            current_preferences = profile_data.get('preferences', {})
            current_preferences.update(preferences)
            
            return self.update_profile(profile_id, {'preferences': current_preferences})
            
        except Exception as e:
            self.logger.logger.error(f"Error updating preferences: {str(e)}")
            return False
    
    def analyze_job_match(self, profile_id: str, job_description: str) -> Dict[str, Any]:
        """
        Analyze job match for personal profile.
        
        Args:
            profile_id: Profile ID
            job_description: Job description text
            
        Returns:
            Job match analysis results
        """
        try:
            profile_data = self.get_profile(profile_id)
            if not profile_data:
                return {'error': 'Profile not found'}
            
            # Basic job match analysis
            analysis = {
                'profile_id': profile_id,
                'analysis_date': datetime.now().isoformat(),
                'job_description': job_description,
                'match_score': 0,
                'strengths': [],
                'gaps': [],
                'recommendations': [],
                'personal_brand_alignment': 0,
                'cultural_fit_score': 0
            }
            
            # Extract skills from profile
            profile_skills = self._extract_skills_from_profile(profile_data)
            
            # Extract requirements from job description
            job_requirements = self._extract_job_requirements(job_description)
            
            # Calculate match score
            analysis['match_score'] = self._calculate_match_score(profile_skills, job_requirements)
            
            # Identify strengths and gaps
            analysis['strengths'] = self._identify_strengths(profile_skills, job_requirements)
            analysis['gaps'] = self._identify_gaps(profile_skills, job_requirements)
            
            # Generate recommendations
            analysis['recommendations'] = self._generate_recommendations(analysis['gaps'])
            
            return analysis
            
        except Exception as e:
            self.logger.logger.error(f"Error analyzing job match: {str(e)}")
            return {'error': str(e)}
    
    def list_profiles(self) -> List[Dict[str, Any]]:
        """
        List all personal profiles.
        
        Returns:
            List of profile summaries
        """
        profiles = []
        
        for profile_file in self.profiles_dir.glob("*.json"):
            try:
                with open(profile_file, 'r') as f:
                    profile_data = json.load(f)
                
                profiles.append({
                    'profile_id': profile_data.get('profile_id'),
                    'profile_name': profile_data.get('profile_name'),
                    'created_at': profile_data.get('created_at'),
                    'last_updated': profile_data.get('last_updated'),
                    'applications_count': len(profile_data.get('application_history', []))
                })
                
            except Exception as e:
                self.logger.logger.warning(f"Error reading profile file {profile_file}: {str(e)}")
        
        return sorted(profiles, key=lambda x: x['last_updated'], reverse=True)
    
    def delete_profile(self, profile_id: str) -> bool:
        """
        Delete a personal profile.
        
        Args:
            profile_id: Profile ID to delete
            
        Returns:
            True if successful, False otherwise
        """
        try:
            profile_file = self.profiles_dir / f"{profile_id}.json"
            if profile_file.exists():
                profile_file.unlink()
                self.logger.logger.info(f"Deleted personal profile: {profile_id}")
                return True
            return False
            
        except Exception as e:
            self.logger.logger.error(f"Error deleting profile {profile_id}: {str(e)}")
            return False
    
    def _generate_profile_id(self, cv_path: Path) -> str:
        """Generate unique profile ID from CV path."""
        content = f"{cv_path.name}_{cv_path.stat().st_mtime}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def _extract_profile_data(self, cv_path: Path) -> Dict[str, Any]:
        """Extract basic profile data from CV file."""
        # This is a simplified extraction - in a real implementation,
        # you would parse the CV content to extract structured data
        return {
            'name': cv_path.stem,
            'skills': [],
            'experience': [],
            'education': [],
            'certifications': []
        }
    
    def _extract_skills_from_profile(self, profile_data: Dict[str, Any]) -> List[str]:
        """Extract skills from profile data."""
        return profile_data.get('skills', [])
    
    def _extract_job_requirements(self, job_description: str) -> Dict[str, Any]:
        """Extract job requirements from job description."""
        # Simplified extraction - in a real implementation,
        # you would use NLP to extract structured requirements
        return {
            'required_skills': [],
            'preferred_skills': [],
            'experience_level': 'mid',
            'industry': 'technology'
        }
    
    def _calculate_match_score(self, profile_skills: List[str], job_requirements: Dict[str, Any]) -> int:
        """Calculate job match score."""
        # Simplified scoring - in a real implementation,
        # you would use more sophisticated matching algorithms
        required_skills = job_requirements.get('required_skills', [])
        if not required_skills:
            return 75  # Default score if no requirements specified
        
        matches = sum(1 for skill in required_skills if skill.lower() in [s.lower() for s in profile_skills])
        return int((matches / len(required_skills)) * 100)
    
    def _identify_strengths(self, profile_skills: List[str], job_requirements: Dict[str, Any]) -> List[str]:
        """Identify personal strengths for the job."""
        required_skills = job_requirements.get('required_skills', [])
        return [skill for skill in profile_skills if skill.lower() in [s.lower() for s in required_skills]]
    
    def _identify_gaps(self, profile_skills: List[str], job_requirements: Dict[str, Any]) -> List[str]:
        """Identify skill gaps for the job."""
        required_skills = job_requirements.get('required_skills', [])
        profile_skills_lower = [s.lower() for s in profile_skills]
        return [skill for skill in required_skills if skill.lower() not in profile_skills_lower]
    
    def _generate_recommendations(self, gaps: List[str]) -> List[str]:
        """Generate recommendations based on skill gaps."""
        recommendations = []
        for gap in gaps:
            recommendations.append(f"Consider learning or highlighting experience with {gap}")
        return recommendations

