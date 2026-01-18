from typing import List, Optional
from datetime import datetime
from urllib.parse import urljoin
import re

from .base_scraper import BaseScraper
from app.models import DocumentCreate, DocumentMetadata
from app.utils import get_logger

logger = get_logger()


class DailyStarScraper(BaseScraper):
    """Scraper for The Daily Star (thedailystar.net)"""
    
    def __init__(self):
        super().__init__(
            site_name="The Daily Star",
            base_url="https://www.thedailystar.net",
            language="en"
        )
        self.latest_url = f"{self.base_url}/frontpage"
    
    def get_article_links(self, max_links: int = 10) -> List[str]:
        """Get article links from The Daily Star"""
        try:
            soup = self._fetch_page(self.latest_url)
            if not soup:
                return []
            
            links = []
            article_elements = soup.find_all('a', href=True)
            
            for element in article_elements:
                href = element.get('href', '')
                
                # Filter for actual articles with IDs in URL
                if any(pattern in href for pattern in ['/news/', '/opinion/', '/business/', '/sports/']):
                    # Look for URLs with numbers (article IDs)
                    if re.search(r'-\d{6,}$', href) or re.search(r'/\d{6,}$', href):
                        full_url = urljoin(self.base_url, href) if not href.startswith('http') else href
                        
                        if full_url not in links:
                            links.append(full_url)
                            if len(links) >= max_links:
                                break
            
            logger.info(f"Found {len(links)} article links from The Daily Star")
            return links
            
        except Exception as e:
            logger.error(f"Error getting article links: {e}")
            return []
    
    def scrape_article(self, url: str) -> Optional[DocumentCreate]:
        """Scrape a single article from The Daily Star"""
        try:
            soup = self._fetch_page(url)
            
            if not soup:
                return None
            
            # Extract title
            title = None
            title_selectors = [
                ('h1', {'class': 'title'}),
                ('h1', {}),
                ('meta', {'property': 'og:title'})
            ]
            
            for tag, attrs in title_selectors:
                if tag == 'meta':
                    element = soup.find(tag, attrs)
                    if element:
                        title = element.get('content')
                        break
                else:
                    element = soup.find(tag, attrs)
                    if element:
                        title = element.get_text()
                        break
            
            if not title:
                logger.warning(f"No title found for {url}")
                return None
            
            title = self._clean_text(title)
            
            # Extract body content
            body_text = ""
            
            # Try different body selectors
            body_selectors = [
                ('div', {'class': 'article-body'}),
                ('div', {'class': 'detail-body'}),
                ('article', {}),
                ('div', {'itemprop': 'articleBody'})
            ]
            
            for tag, attrs in body_selectors:
                body_element = soup.find(tag, attrs)
                if body_element:
                    # Get all paragraphs
                    paragraphs = body_element.find_all('p')
                    body_text = ' '.join([p.get_text() for p in paragraphs])
                    break
            
            # Fallback: get all paragraphs
            if not body_text:
                paragraphs = soup.find_all('p')
                body_text = ' '.join([p.get_text() for p in paragraphs[:10]])  # First 10 paragraphs
            
            body_text = self._clean_text(body_text)
            
            if not body_text or len(body_text) < 100:
                logger.warning(f"No substantial body content found for {url}")
                return None
            
            # Extract date
            date = None
            date_selectors = [
                ('meta', {'property': 'article:published_time'}),
                ('time', {'datetime': True}),
                ('span', {'class': 'date'})
            ]
            
            for tag, attrs in date_selectors:
                element = soup.find(tag, attrs)
                if element:
                    if tag == 'meta':
                        date_str = element.get('content')
                    elif tag == 'time':
                        date_str = element.get('datetime')
                    else:
                        date_str = element.get_text()
                    
                    if date_str:
                        try:
                            # Try parsing ISO format
                            date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                            break
                        except:
                            pass
            
            # Use current time if no date found
            if not date:
                date = datetime.utcnow()
                logger.warning(f"No date found for {url}, using current time")
            
            # Count tokens (simple word count for now)
            tokens_count = len(body_text.split())
            
            # Create metadata
            metadata = DocumentMetadata(
                tokens_count=tokens_count,
                source=self.site_name,
                named_entities=[]
            )
            
            # Create document
            document = DocumentCreate(
                title=title,
                body=body_text,
                url=url,
                date=date,
                language=self.language,
                metadata=metadata
            )
            
            return document
            
        except Exception as e:
            logger.error(f"Error scraping article {url}: {e}")
            return None
