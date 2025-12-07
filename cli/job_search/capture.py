"""
Content Capture Engine
Captures job posting page content as Markdown and/or PDF using Playwright.
"""

from typing import Dict, Any, Optional, Tuple
from pathlib import Path
import hashlib
from urllib.parse import urlparse

from .job_config import JobSearchConfig
from cli.logger import CVProcessorLogger

# Try to import optional dependencies
try:
    import html2text
    HTML2TEXT_AVAILABLE = True
except ImportError:
    HTML2TEXT_AVAILABLE = False

try:
    from playwright.sync_api import sync_playwright, Browser, Page, TimeoutError as PlaywrightTimeoutError
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False


class CaptureEngine:
    """
    Engine for capturing job posting page content.
    
    Uses Playwright for rendering and HTML to Markdown conversion
    for extracting readable content. Also supports PDF generation.
    """

    def __init__(self, config: Optional[JobSearchConfig] = None):
        """
        Initialize capture engine.
        
        Args:
            config: Job search configuration
        """
        self.config = config or JobSearchConfig()
        self.logger = CVProcessorLogger()
        self.capture_settings = self.config.get_capture_settings()
        self.browser: Optional[Browser] = None
        self.playwright = None
        
        if not PLAYWRIGHT_AVAILABLE:
            self.logger.logger.warning(
                "Playwright not available. Install with: pip install playwright && playwright install chromium"
            )

    def __enter__(self):
        """Context manager entry."""
        if PLAYWRIGHT_AVAILABLE:
            self.playwright = sync_playwright().start()
            self.browser = self.playwright.chromium.launch(headless=True)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()

    def capture_markdown(
        self,
        url: str,
        check_linkedin: bool = True
    ) -> Optional[str]:
        """
        Capture page content as Markdown.
        
        Args:
            url: URL to capture
            check_linkedin: Whether to check for LinkedIn URLs
            
        Returns:
            Markdown content or None if failed
        """
        if not PLAYWRIGHT_AVAILABLE or not HTML2TEXT_AVAILABLE:
            error_msg = "Capture dependencies not available" if not PLAYWRIGHT_AVAILABLE and not HTML2TEXT_AVAILABLE else (
                "Playwright not available" if not PLAYWRIGHT_AVAILABLE else "html2text not available"
            )
            self.logger.logger.error(error_msg + ". Install with: pip install playwright html2text && playwright install chromium")
            return None
        
        # Check for LinkedIn
        if check_linkedin and self._is_linkedin_url(url):
            self.logger.logger.warning(
                f"LinkedIn URL detected: {url}. "
                "Single-URL LinkedIn capture allowed but may violate ToS for automated collection."
            )
        
        timeout = self.capture_settings.get('timeout', 30) * 1000  # Convert to ms
        user_agent = self.capture_settings.get('user_agent', '')
        
        # Configure HTML to Markdown converter
        h = html2text.HTML2Text()
        h.ignore_links = False
        h.ignore_images = True
        h.body_width = 0  # Don't wrap lines
        h.unicode_snob = True
        
        try:
            # Open page
            if not self.browser:
                self.logger.logger.error("Browser not initialized")
                return None
            
            page = self.browser.new_page()
            
            # Set user agent if configured
            if user_agent:
                page.set_extra_http_headers({'User-Agent': user_agent})
            
            # Navigate and wait for content
            page.goto(url, wait_until='networkidle', timeout=timeout)
            page.wait_for_timeout(2000)  # Additional wait for dynamic content
            
            # Get HTML content
            html_content = page.content()
            
            # Convert to Markdown
            md_content = h.handle(html_content)
            
            # Clean up
            page.close()
            
            self.logger.logger.info(f"Captured Markdown from {url}")
            return md_content
            
        except PlaywrightTimeoutError:
            self.logger.logger.error(f"Timeout capturing {url}")
            return None
        except Exception as e:
            self.logger.logger.error(f"Error capturing Markdown from {url}: {e}")
            return None

    def capture_pdf(
        self,
        url: str,
        check_linkedin: bool = True
    ) -> Optional[bytes]:
        """
        Capture page as PDF.
        
        Args:
            url: URL to capture
            check_linkedin: Whether to check for LinkedIn URLs
            
        Returns:
            PDF content as bytes or None if failed
        """
        if not PLAYWRIGHT_AVAILABLE:
            self.logger.logger.error("Playwright not available")
            return None
        
        # Check for LinkedIn
        if check_linkedin and self._is_linkedin_url(url):
            self.logger.logger.warning(
                f"LinkedIn URL detected: {url}. "
                "Single-URL LinkedIn capture allowed but may violate ToS for automated collection."
            )
        
        timeout = self.capture_settings.get('timeout', 30) * 1000  # Convert to ms
        user_agent = self.capture_settings.get('user_agent', '')
        
        try:
            # Open page
            if not self.browser:
                self.logger.logger.error("Browser not initialized")
                return None
            
            page = self.browser.new_page()
            
            # Set user agent if configured
            if user_agent:
                page.set_extra_http_headers({'User-Agent': user_agent})
            
            # Navigate and wait for content
            page.goto(url, wait_until='networkidle', timeout=timeout)
            page.wait_for_timeout(2000)  # Additional wait for dynamic content
            
            # Generate PDF
            pdf_content = page.pdf(format='A4', print_background=True)
            
            # Clean up
            page.close()
            
            self.logger.logger.info(f"Captured PDF from {url}")
            return pdf_content
            
        except PlaywrightTimeoutError:
            self.logger.logger.error(f"Timeout capturing PDF from {url}")
            return None
        except Exception as e:
            self.logger.logger.error(f"Error capturing PDF from {url}: {e}")
            return None

    def capture_both(
        self,
        url: str,
        check_linkedin: bool = True,
        retry_count: Optional[int] = None
    ) -> Tuple[Optional[str], Optional[bytes], Dict[str, Any]]:
        """
        Capture both Markdown and PDF with retry logic.
        
        Args:
            url: URL to capture
            check_linkedin: Whether to check for LinkedIn URLs
            retry_count: Number of retries (defaults to config value)
            
        Returns:
            Tuple of (markdown_content, pdf_content, error_info)
            error_info: {'stage': str, 'url': str, 'message': str}
        """
        retries = retry_count if retry_count is not None else self.capture_settings.get('retry_count', 1)
        
        md_content = None
        pdf_content = None
        error_info = None
        
        # Try to capture Markdown
        for attempt in range(retries + 1):
            try:
                md_content = self.capture_markdown(url, check_linkedin=check_linkedin)
                if md_content:
                    break
            except Exception as e:
                if attempt == retries:
                    error_info = {
                        'stage': 'capture_markdown',
                        'url': url,
                        'message': str(e)
                    }
        
        # Try to capture PDF
        for attempt in range(retries + 1):
            try:
                pdf_content = self.capture_pdf(url, check_linkedin=check_linkedin)
                if pdf_content:
                    break
            except Exception as e:
                if attempt == retries and not error_info:
                    error_info = {
                        'stage': 'capture_pdf',
                        'url': url,
                        'message': str(e)
                    }
        
        return md_content, pdf_content, error_info

    def _is_linkedin_url(self, url: str) -> bool:
        """
        Check if URL is a LinkedIn URL.
        
        Args:
            url: URL to check
            
        Returns:
            True if LinkedIn URL
        """
        parsed = urlparse(url)
        return 'linkedin.com' in parsed.netloc.lower()

    def should_skip_linkedin(self, urls: list, bulk_threshold: int = 10) -> Tuple[list, list]:
        """
        Check if LinkedIn URLs should be skipped in bulk mode.
        
        Args:
            urls: List of URLs to check
            bulk_threshold: Number of URLs that constitutes "bulk"
            
        Returns:
            Tuple of (urls_to_process, skipped_urls)
        """
        if not urls:
            return [], []
        
        linkedin_urls = [url for url in urls if self._is_linkedin_url(url)]
        
        # If too many LinkedIn URLs, skip them all
        if len(linkedin_urls) >= bulk_threshold:
            self.logger.logger.warning(
                f"Skipping {len(linkedin_urls)} LinkedIn URLs in bulk capture mode "
                "to comply with ToS"
            )
            return [url for url in urls if not self._is_linkedin_url(url)], linkedin_urls
        
        return urls, []

