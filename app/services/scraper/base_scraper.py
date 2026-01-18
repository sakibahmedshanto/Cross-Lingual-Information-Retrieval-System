import time
import random
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from datetime import datetime
import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from urllib.parse import urljoin, urlparse

from app.models import DocumentCreate, DocumentMetadata
from app.config import get_settings
from app.utils import get_logger

logger = get_logger()
settings = get_settings()


class BaseScraper(ABC):
    """
    Abstract base class for news site scrapers with anti-blocking measures
    """
    
    def __init__(self, site_name: str, base_url: str, language: str):
        self.site_name = site_name
        self.base_url = base_url
        self.language = language
        self.ua = UserAgent()
        self.session = self._create_session()
        self.scraped_count = 0
        self.failed_urls = []
        
    def _create_session(self) -> requests.Session:
        """Create a requests session with proper headers"""
        session = requests.Session()
        session.headers.update({
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9,bn;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        return session
    
    def _random_delay(self):
        """Add random delay between requests to avoid blocking"""
        delay = random.uniform(settings.scraping_delay_min, settings.scraping_delay_max)
        logger.debug(f"Waiting {delay:.2f} seconds before next request...")
        time.sleep(delay)
    
    def _fetch_page(self, url: str, retries: int = None) -> Optional[BeautifulSoup]:
        """
        Fetch a page with retry logic and anti-blocking measures
        
        Args:
            url: URL to fetch
            retries: Number of retries (default from settings)
            
        Returns:
            BeautifulSoup object or None if failed
        """
        if retries is None:
            retries = settings.scraping_max_retries
            
        for attempt in range(retries):
            try:
                # Rotate user agent
                self.session.headers['User-Agent'] = self.ua.random
                
                logger.debug(f"Fetching {url} (attempt {attempt + 1}/{retries})")
                
                response = self.session.get(
                    url,
                    timeout=settings.scraping_timeout,
                    allow_redirects=True
                )
                
                # Check for successful response
                if response.status_code == 200:
                    logger.info(f"Successfully fetched: {url}")
                    # Use response.text instead of response.content to handle encoding automatically
                    return BeautifulSoup(response.text, 'lxml')
                
                # Handle specific status codes
                elif response.status_code == 429:  # Too Many Requests
                    wait_time = (attempt + 1) * 10  # Exponential backoff
                    logger.warning(f"Rate limited (429). Waiting {wait_time}s...")
                    time.sleep(wait_time)
                    continue
                    
                elif response.status_code == 403:  # Forbidden
                    logger.warning(f"Access forbidden (403) for {url}")
                    return None
                    
                elif response.status_code == 404:  # Not Found
                    logger.warning(f"Page not found (404): {url}")
                    return None
                    
                else:
                    logger.warning(f"Unexpected status {response.status_code} for {url}")
                    
            except requests.Timeout:
                logger.warning(f"Timeout fetching {url} (attempt {attempt + 1})")
                
            except requests.RequestException as e:
                logger.error(f"Request error fetching {url}: {e}")
                
            # Wait before retry
            if attempt < retries - 1:
                self._random_delay()
        
        logger.error(f"Failed to fetch {url} after {retries} attempts")
        return None
    
    @abstractmethod
    def get_article_links(self, max_links: int = 10) -> List[str]:
        """
        Get article links from the site
        
        Args:
            max_links: Maximum number of links to retrieve
            
        Returns:
            List of article URLs
        """
        pass
    
    @abstractmethod
    def scrape_article(self, url: str) -> Optional[DocumentCreate]:
        """
        Scrape a single article
        
        Args:
            url: Article URL
            
        Returns:
            DocumentCreate object or None if failed
        """
        pass
    
    def scrape_multiple(self, count: int = 5) -> List[DocumentCreate]:
        """
        Scrape multiple articles with anti-blocking measures
        
        Args:
            count: Number of articles to scrape
            
        Returns:
            List of DocumentCreate objects
        """
        logger.info(f"Starting to scrape {count} articles from {self.site_name}")
        
        # Get article links
        article_links = self.get_article_links(max_links=count * 2)  # Get extra in case some fail
        
        if not article_links:
            logger.error(f"No article links found for {self.site_name}")
            return []
        
        logger.info(f"Found {len(article_links)} article links")
        
        documents = []
        
        for i, url in enumerate(article_links[:count]):
            try:
                logger.info(f"Scraping article {i+1}/{count}: {url}")
                
                document = self.scrape_article(url)
                
                if document:
                    documents.append(document)
                    self.scraped_count += 1
                    logger.success(f"Successfully scraped: {document.title[:50]}...")
                else:
                    self.failed_urls.append(url)
                    logger.warning(f"Failed to scrape: {url}")
                
                # Add delay between articles (except for last one)
                if i < count - 1:
                    self._random_delay()
                    
            except Exception as e:
                logger.error(f"Error scraping {url}: {e}")
                self.failed_urls.append(url)
        
        logger.info(f"Scraping completed: {len(documents)}/{count} successful")
        
        return documents
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        if not text:
            return ""
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Remove common artifacts
        text = text.replace('\xa0', ' ')
        text = text.replace('\u200b', '')
        
        return text.strip()
    
    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse date string to datetime object"""
        # This will be implemented specifically for each site
        # For now, return current time
        return datetime.utcnow()
