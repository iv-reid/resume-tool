"""
Job Post Scraper for URL-based Job Description Import
Scrapes job postings from various job board URLs.
"""

import re
from typing import Dict, Any, Optional
from pathlib import Path
import urllib.parse

try:
    import requests
    from bs4 import BeautifulSoup
    SCRAPING_AVAILABLE = True
except ImportError:
    SCRAPING_AVAILABLE = False

from .logger import CVProcessorLogger


class JobPostScraper:
    """Scrapes job postings from URLs."""

    SUPPORTED_DOMAINS = {
        'linkedin.com': '_scrape_linkedin',
        'indeed.com': '_scrape_indeed',
        'glassdoor.com': '_scrape_glassdoor',
        'monster.com': '_scrape_monster',
        'ziprecruiter.com': '_scrape_ziprecruiter',
        'dice.com': '_scrape_dice',
        'careerbuilder.com': '_scrape_careerbuilder',
    }

    def __init__(self):
        """Initialize the scraper."""
        self.logger = CVProcessorLogger()
        
        if not SCRAPING_AVAILABLE:
            self.logger.logger.warning(
                "Web scraping dependencies not available. Install with: pip install requests beautifulsoup4"
            )

    def is_supported(self, url: str) -> bool:
        """
        Check if URL is from a supported job board.

        Args:
            url: URL to check

        Returns:
            True if supported, False otherwise
        """
        try:
            parsed = urllib.parse.urlparse(url)
            domain = parsed.netloc.lower().replace('www.', '')
            
            # Check exact domain match
            if domain in self.SUPPORTED_DOMAINS:
                return True
            
            # Check partial domain match (e.g., jobs.linkedin.com)
            for supported_domain in self.SUPPORTED_DOMAINS.keys():
                if supported_domain in domain:
                    return True
            
            return False
        except Exception:
            return False

    def scrape(self, url: str) -> Dict[str, Any]:
        """
        Scrape job posting from URL.

        Args:
            url: URL of the job posting

        Returns:
            Dictionary with job posting details
        """
        if not SCRAPING_AVAILABLE:
            return {
                'success': False,
                'error': 'Web scraping not available. Install dependencies with: pip install requests beautifulsoup4'
            }

        try:
            # Parse domain to determine scraper method
            parsed = urllib.parse.urlparse(url)
            domain = parsed.netloc.lower().replace('www.', '')
            
            # Find matching scraper
            scraper_method = None
            for supported_domain in self.SUPPORTED_DOMAINS.keys():
                if supported_domain in domain:
                    scraper_method = getattr(self, self.SUPPORTED_DOMAINS[supported_domain])
                    break
            
            if not scraper_method:
                # Fallback to generic scraper
                scraper_method = self._scrape_generic
            
            # Fetch and parse
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            result = scraper_method(soup, url)
            
            result['url'] = url
            result['success'] = True
            
            return result

        except requests.RequestException as e:
            self.logger.logger.error(f"Request failed for {url}: {e}")
            return {
                'success': False,
                'error': f'Failed to fetch URL: {str(e)}',
                'url': url
            }
        except Exception as e:
            self.logger.logger.error(f"Scraping failed for {url}: {e}")
            return {
                'success': False,
                'error': f'Scraping failed: {str(e)}',
                'url': url
            }

    def _scrape_linkedin(self, soup: BeautifulSoup, url: str) -> Dict[str, Any]:
        """Scrape LinkedIn job posting."""
        job_data = {}
        
        # Try to find job title
        title_elem = soup.find('h1', class_=re.compile('job.*title', re.I)) or \
                     soup.find('h1', {'data-test-id': 'job-posting-title'})
        job_data['title'] = title_elem.get_text(strip=True) if title_elem else 'Job Posting'
        
        # Try to find company
        company_elem = soup.find('a', class_=re.compile('company.*name', re.I)) or \
                       soup.find('div', class_=re.compile('company.*name', re.I))
        job_data['company'] = company_elem.get_text(strip=True) if company_elem else None
        
        # Get job description
        desc_elem = soup.find('div', class_=re.compile('description.*text|job.*description', re.I)) or \
                    soup.find('div', {'id': 'job-details'})
        
        if desc_elem:
            # Clean up the description
            for script in desc_elem(['script', 'style']):
                script.decompose()
            job_data['description'] = desc_elem.get_text(separator='\n\n', strip=True)
        else:
            job_data['description'] = soup.get_text(separator='\n\n', strip=True)
        
        # Try to find location
        location_elem = soup.find('span', class_=re.compile('job.*location', re.I)) or \
                        soup.find('div', class_=re.compile('location', re.I))
        job_data['location'] = location_elem.get_text(strip=True) if location_elem else None
        
        return job_data

    def _scrape_indeed(self, soup: BeautifulSoup, url: str) -> Dict[str, Any]:
        """Scrape Indeed job posting."""
        job_data = {}
        
        title_elem = soup.find('h1', class_=re.compile('job.*title', re.I))
        job_data['title'] = title_elem.get_text(strip=True) if title_elem else 'Job Posting'
        
        company_elem = soup.find('div', {'data-testid': 'company-name'}) or \
                       soup.find('div', class_=re.compile('company.*name', re.I))
        job_data['company'] = company_elem.get_text(strip=True) if company_elem else None
        
        desc_elem = soup.find('div', {'id': 'jobDescriptionText'}) or \
                    soup.find('div', class_=re.compile('job.*description', re.I))
        
        if desc_elem:
            for script in desc_elem(['script', 'style']):
                script.decompose()
            job_data['description'] = desc_elem.get_text(separator='\n\n', strip=True)
        else:
            job_data['description'] = soup.get_text(separator='\n\n', strip=True)
        
        location_elem = soup.find('div', {'data-testid': 'job-location'}) or \
                        soup.find('div', class_=re.compile('location', re.I))
        job_data['location'] = location_elem.get_text(strip=True) if location_elem else None
        
        return job_data

    def _scrape_glassdoor(self, soup: BeautifulSoup, url: str) -> Dict[str, Any]:
        """Scrape Glassdoor job posting."""
        job_data = {}
        
        title_elem = soup.find('h2', class_=re.compile('job.*title|title', re.I)) or \
                     soup.find('h1', class_=re.compile('title', re.I))
        job_data['title'] = title_elem.get_text(strip=True) if title_elem else 'Job Posting'
        
        company_elem = soup.find('span', class_=re.compile('employer', re.I))
        job_data['company'] = company_elem.get_text(strip=True) if company_elem else None
        
        desc_elem = soup.find('div', {'id': 'JobDescContainer'}) or \
                    soup.find('div', class_=re.compile('description', re.I))
        
        if desc_elem:
            for script in desc_elem(['script', 'style']):
                script.decompose()
            job_data['description'] = desc_elem.get_text(separator='\n\n', strip=True)
        else:
            job_data['description'] = soup.get_text(separator='\n\n', strip=True)
        
        return job_data

    def _scrape_monster(self, soup: BeautifulSoup, url: str) -> Dict[str, Any]:
        """Scrape Monster job posting."""
        return self._scrape_generic(soup, url)

    def _scrape_ziprecruiter(self, soup: BeautifulSoup, url: str) -> Dict[str, Any]:
        """Scrape ZipRecruiter job posting."""
        return self._scrape_generic(soup, url)

    def _scrape_dice(self, soup: BeautifulSoup, url: str) -> Dict[str, Any]:
        """Scrape Dice job posting."""
        return self._scrape_generic(soup, url)

    def _scrape_careerbuilder(self, soup: BeautifulSoup, url: str) -> Dict[str, Any]:
        """Scrape CareerBuilder job posting."""
        return self._scrape_generic(soup, url)

    def _scrape_generic(self, soup: BeautifulSoup, url: str) -> Dict[str, Any]:
        """
        Generic scraper for unknown job boards.

        Args:
            soup: BeautifulSoup object
            url: Original URL

        Returns:
            Dictionary with job posting details
        """
        job_data = {}
        
        # Try to find title in common locations
        title_selectors = [
            ('h1', {}),
            ('h1', {'class': re.compile('title', re.I)}),
            ('h2', {'class': re.compile('title', re.I)}),
        ]
        
        for tag, attrs in title_selectors:
            elem = soup.find(tag, attrs) or soup.find(tag)
            if elem:
                job_data['title'] = elem.get_text(strip=True)
                break
        else:
            job_data['title'] = 'Job Posting'
        
        # Try to find description - look for main content area
        desc_elem = soup.find('main') or \
                    soup.find('article') or \
                    soup.find('div', {'id': re.compile('content|description|body', re.I)}) or \
                    soup.find('div', {'class': re.compile('content|description|body', re.I)})
        
        if desc_elem:
            # Remove unwanted elements
            for unwanted in desc_elem(['script', 'style', 'nav', 'footer', 'header', 'aside']):
                unwanted.decompose()
            job_data['description'] = desc_elem.get_text(separator='\n\n', strip=True)
        else:
            # Fallback to body text
            body = soup.find('body')
            if body:
                for script in body(['script', 'style', 'nav', 'footer', 'header']):
                    script.decompose()
                job_data['description'] = body.get_text(separator='\n\n', strip=True)
            else:
                job_data['description'] = soup.get_text(separator='\n\n', strip=True)
        
        # Try to find company or location in meta tags
        company_elem = soup.find('meta', {'property': 'og:site_name'})
        if company_elem:
            job_data['company'] = company_elem.get('content')
        
        return job_data

