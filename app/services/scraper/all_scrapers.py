"""
All 10 news site scrapers - 5 English + 5 Bangla
"""
from typing import List, Optional
from datetime import datetime
from urllib.parse import urljoin
import re

from .base_scraper import BaseScraper
from app.models import DocumentCreate, DocumentMetadata
from app.utils import get_logger

logger = get_logger()


# ==================== ENGLISH SCRAPERS ====================

class DailyStarScraper(BaseScraper):
    """The Daily Star - thedailystar.net"""
    
    def __init__(self):
        super().__init__("The Daily Star", "https://www.thedailystar.net", "en")
        self.latest_url = f"{self.base_url}/latest"
    
    def get_article_links(self, max_links: int = 10) -> List[str]:
        try:
            soup = self._fetch_page(self.latest_url)
            if not soup:
                return []
            
            links = []
            for a in soup.find_all('a', href=True):
                href = a.get('href', '')
                # Look for full article URLs with IDs
                if any(p in href for p in ['/news/', '/opinion/', '/business/', '/sports/']):
                    if re.search(r'-\d{6,}$', href):  # Ends with hyphen and 6+ digits
                        full_url = urljoin(self.base_url, href)
                        if full_url not in links:
                            links.append(full_url)
                            if len(links) >= max_links:
                                break
            
            logger.info(f"Found {len(links)} article links from {self.site_name}")
            return links
        except Exception as e:
            logger.error(f"Error getting links from {self.site_name}: {e}")
            return []
    
    def scrape_article(self, url: str) -> Optional[DocumentCreate]:
        try:
            soup = self._fetch_page(url)
            if not soup:
                return None
            
            # Title
            title = None
            for selector in [('h1', {}), ('meta', {'property': 'og:title'})]:
                elem = soup.find(*selector)
                if elem:
                    title = elem.get('content') if selector[0] == 'meta' else elem.get_text()
                    break
            
            if not title:
                return None
            title = self._clean_text(title)
            
            # Body
            body_text = ""
            for selector in [('div', {'class': 'article-body'}), ('article', {})]:
                body = soup.find(*selector)
                if body:
                    paragraphs = body.find_all('p')
                    body_text = ' '.join([p.get_text() for p in paragraphs])
                    break
            
            if not body_text or len(body_text) < 100:
                return None
            body_text = self._clean_text(body_text)
            
            # Date
            date = datetime.utcnow()
            for selector in [('meta', {'property': 'article:published_time'}), ('time', {})]:
                elem = soup.find(*selector)
                if elem:
                    date_str = elem.get('content') or elem.get('datetime') or elem.get_text()
                    try:
                        date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                        break
                    except:
                        pass
            
            return DocumentCreate(
                title=title,
                body=body_text,
                url=url,
                date=date,
                language=self.language,
                metadata=DocumentMetadata(
                    tokens_count=len(body_text.split()),
                    source=self.site_name
                )
            )
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return None


class NewAgeScraper(BaseScraper):
    """New Age - newagebd.net"""
    
    def __init__(self):
        super().__init__("New Age", "https://www.newagebd.net", "en")
        self.latest_url = f"{self.base_url}/latest-news"
    
    def get_article_links(self, max_links: int = 10) -> List[str]:
        try:
            soup = self._fetch_page(self.latest_url)
            if not soup:
                return []
            
            links = []
            for a in soup.find_all('a', href=True):
                href = a.get('href', '')
                if '/article/' in href or re.search(r'/\d{6,}/', href):
                    full_url = urljoin(self.base_url, href)
                    if full_url not in links:
                        links.append(full_url)
                        if len(links) >= max_links:
                            break
            
            logger.info(f"Found {len(links)} article links from {self.site_name}")
            return links
        except Exception as e:
            logger.error(f"Error getting links from {self.site_name}: {e}")
            return []
    
    def scrape_article(self, url: str) -> Optional[DocumentCreate]:
        try:
            soup = self._fetch_page(url)
            if not soup:
                return None
            
            title = soup.find('h1')
            if not title:
                return None
            title = self._clean_text(title.get_text())
            
            body_text = ""
            article = soup.find('article') or soup.find('div', class_='article-content')
            if article:
                paragraphs = article.find_all('p')
                body_text = ' '.join([p.get_text() for p in paragraphs])
            
            if not body_text or len(body_text) < 100:
                return None
            body_text = self._clean_text(body_text)
            
            return DocumentCreate(
                title=title,
                body=body_text,
                url=url,
                date=datetime.utcnow(),
                language=self.language,
                metadata=DocumentMetadata(
                    tokens_count=len(body_text.split()),
                    source=self.site_name
                )
            )
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return None


class DhakaTribuneScraper(BaseScraper):
    """Dhaka Tribune - dhakatribune.com"""
    
    def __init__(self):
        super().__init__("Dhaka Tribune", "https://www.dhakatribune.com", "en")
        self.latest_url = f"{self.base_url}/latest"
    
    def get_article_links(self, max_links: int = 10) -> List[str]:
        try:
            soup = self._fetch_page(self.latest_url)
            if not soup:
                return []
            
            links = []
            for a in soup.find_all('a', href=True):
                href = a.get('href', '')
                if re.search(r'/\d{4}/\d{2}/\d{2}/', href):  # Date pattern in URL
                    full_url = urljoin(self.base_url, href)
                    if full_url not in links and '/category/' not in full_url:
                        links.append(full_url)
                        if len(links) >= max_links:
                            break
            
            logger.info(f"Found {len(links)} article links from {self.site_name}")
            return links
        except Exception as e:
            logger.error(f"Error getting links from {self.site_name}: {e}")
            return []
    
    def scrape_article(self, url: str) -> Optional[DocumentCreate]:
        try:
            soup = self._fetch_page(url)
            if not soup:
                return None
            
            title = soup.find('h1')
            if not title:
                return None
            title = self._clean_text(title.get_text())
            
            body_text = ""
            article = soup.find('div', class_='article-body') or soup.find('article')
            if article:
                paragraphs = article.find_all('p')
                body_text = ' '.join([p.get_text() for p in paragraphs])
            
            if not body_text or len(body_text) < 100:
                return None
            body_text = self._clean_text(body_text)
            
            return DocumentCreate(
                title=title,
                body=body_text,
                url=url,
                date=datetime.utcnow(),
                language=self.language,
                metadata=DocumentMetadata(
                    tokens_count=len(body_text.split()),
                    source=self.site_name
                )
            )
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return None


class DailySunScraper(BaseScraper):
    """Daily Sun - daily-sun.com"""
    
    def __init__(self):
        super().__init__("Daily Sun", "https://www.daily-sun.com", "en")
        self.latest_url = f"{self.base_url}/latest"
    
    def get_article_links(self, max_links: int = 10) -> List[str]:
        try:
            soup = self._fetch_page(self.latest_url)
            if not soup:
                return []
            
            links = []
            for a in soup.find_all('a', href=True):
                href = a.get('href', '')
                if '/post/' in href or '/news/' in href:
                    full_url = urljoin(self.base_url, href)
                    if full_url not in links:
                        links.append(full_url)
                        if len(links) >= max_links:
                            break
            
            logger.info(f"Found {len(links)} article links from {self.site_name}")
            return links
        except Exception as e:
            logger.error(f"Error getting links from {self.site_name}: {e}")
            return []
    
    def scrape_article(self, url: str) -> Optional[DocumentCreate]:
        try:
            soup = self._fetch_page(url)
            if not soup:
                return None
            
            title = soup.find('h1') or soup.find('h2', class_='title')
            if not title:
                return None
            title = self._clean_text(title.get_text())
            
            body_text = ""
            content = soup.find('div', class_='content') or soup.find('article')
            if content:
                paragraphs = content.find_all('p')
                body_text = ' '.join([p.get_text() for p in paragraphs])
            
            if not body_text or len(body_text) < 100:
                return None
            body_text = self._clean_text(body_text)
            
            return DocumentCreate(
                title=title,
                body=body_text,
                url=url,
                date=datetime.utcnow(),
                language=self.language,
                metadata=DocumentMetadata(
                    tokens_count=len(body_text.split()),
                    source=self.site_name
                )
            )
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return None


class NewNationScraper(BaseScraper):
    """The New Nation - dailynewnation.com"""
    
    def __init__(self):
        super().__init__("The New Nation", "https://www.dailynewnation.com", "en")
        self.latest_url = f"{self.base_url}/latest"
    
    def get_article_links(self, max_links: int = 10) -> List[str]:
        try:
            soup = self._fetch_page(self.latest_url)
            if not soup:
                return []
            
            links = []
            for a in soup.find_all('a', href=True):
                href = a.get('href', '')
                if '/news/' in href or '/article/' in href:
                    full_url = urljoin(self.base_url, href)
                    if full_url not in links:
                        links.append(full_url)
                        if len(links) >= max_links:
                            break
            
            logger.info(f"Found {len(links)} article links from {self.site_name}")
            return links
        except Exception as e:
            logger.error(f"Error getting links from {self.site_name}: {e}")
            return []
    
    def scrape_article(self, url: str) -> Optional[DocumentCreate]:
        try:
            soup = self._fetch_page(url)
            if not soup:
                return None
            
            title = soup.find('h1')
            if not title:
                return None
            title = self._clean_text(title.get_text())
            
            body_text = ""
            article = soup.find('article') or soup.find('div', class_='article-content')
            if article:
                paragraphs = article.find_all('p')
                body_text = ' '.join([p.get_text() for p in paragraphs])
            
            if not body_text or len(body_text) < 100:
                return None
            body_text = self._clean_text(body_text)
            
            return DocumentCreate(
                title=title,
                body=body_text,
                url=url,
                date=datetime.utcnow(),
                language=self.language,
                metadata=DocumentMetadata(
                    tokens_count=len(body_text.split()),
                    source=self.site_name
                )
            )
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return None


# ==================== BANGLA SCRAPERS ====================

class ProthomAloBanglaScraper(BaseScraper):
    """Prothom Alo - prothomalo.com"""
    
    def __init__(self):
        super().__init__("Prothom Alo", "https://www.prothomalo.com", "bn")
        self.latest_url = f"{self.base_url}/latest"
    
    def get_article_links(self, max_links: int = 10) -> List[str]:
        try:
            soup = self._fetch_page(self.latest_url)
            if not soup:
                return []
            
            links = []
            for a in soup.find_all('a', href=True):
                href = a.get('href', '')
                if re.search(r'-\d{6,}$', href):  # Articles end with ID
                    full_url = urljoin(self.base_url, href)
                    if full_url not in links:
                        links.append(full_url)
                        if len(links) >= max_links:
                            break
            
            logger.info(f"Found {len(links)} article links from {self.site_name}")
            return links
        except Exception as e:
            logger.error(f"Error getting links from {self.site_name}: {e}")
            return []
    
    def scrape_article(self, url: str) -> Optional[DocumentCreate]:
        try:
            soup = self._fetch_page(url)
            if not soup:
                return None
            
            title = soup.find('h1')
            if not title:
                return None
            title = self._clean_text(title.get_text())
            
            body_text = ""
            story = soup.find('div', class_='story-element') or soup.find('article')
            if story:
                paragraphs = story.find_all('p')
                body_text = ' '.join([p.get_text() for p in paragraphs])
            
            if not body_text or len(body_text) < 100:
                return None
            body_text = self._clean_text(body_text)
            
            return DocumentCreate(
                title=title,
                body=body_text,
                url=url,
                date=datetime.utcnow(),
                language=self.language,
                metadata=DocumentMetadata(
                    tokens_count=len(body_text.split()),
                    source=self.site_name
                )
            )
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return None


class BDNews24BanglaScraper(BaseScraper):
    """BD News 24 Bangla - bangla.bdnews24.com"""
    
    def __init__(self):
        super().__init__("BD News 24 Bangla", "https://bangla.bdnews24.com", "bn")
        self.latest_url = f"{self.base_url}/latest"
    
    def get_article_links(self, max_links: int = 10) -> List[str]:
        try:
            soup = self._fetch_page(self.latest_url)
            if not soup:
                return []
            
            links = []
            for a in soup.find_all('a', href=True):
                href = a.get('href', '')
                if re.search(r'/\d{4}/\d{2}/\d{2}/', href):  # Date in URL
                    full_url = urljoin(self.base_url, href)
                    if full_url not in links:
                        links.append(full_url)
                        if len(links) >= max_links:
                            break
            
            logger.info(f"Found {len(links)} article links from {self.site_name}")
            return links
        except Exception as e:
            logger.error(f"Error getting links from {self.site_name}: {e}")
            return []
    
    def scrape_article(self, url: str) -> Optional[DocumentCreate]:
        try:
            soup = self._fetch_page(url)
            if not soup:
                return None
            
            title = soup.find('h1', class_='title')
            if not title:
                return None
            title = self._clean_text(title.get_text())
            
            body_text = ""
            content = soup.find('div', class_='print_view') or soup.find('article')
            if content:
                paragraphs = content.find_all('p')
                body_text = ' '.join([p.get_text() for p in paragraphs])
            
            if not body_text or len(body_text) < 100:
                return None
            body_text = self._clean_text(body_text)
            
            return DocumentCreate(
                title=title,
                body=body_text,
                url=url,
                date=datetime.utcnow(),
                language=self.language,
                metadata=DocumentMetadata(
                    tokens_count=len(body_text.split()),
                    source=self.site_name
                )
            )
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return None


class KalerKanthoScraper(BaseScraper):
    """Kaler Kantho - kalerkantho.com"""
    
    def __init__(self):
        super().__init__("Kaler Kantho", "https://www.kalerkantho.com", "bn")
        self.latest_url = f"{self.base_url}/online"
    
    def get_article_links(self, max_links: int = 10) -> List[str]:
        try:
            soup = self._fetch_page(self.latest_url)
            if not soup:
                return []
            
            links = []
            for a in soup.find_all('a', href=True):
                href = a.get('href', '')
                if '/print-edition/' in href or '/online/' in href:
                    if re.search(r'/\d{6,}$', href):
                        full_url = urljoin(self.base_url, href)
                        if full_url not in links:
                            links.append(full_url)
                            if len(links) >= max_links:
                                break
            
            logger.info(f"Found {len(links)} article links from {self.site_name}")
            return links
        except Exception as e:
            logger.error(f"Error getting links from {self.site_name}: {e}")
            return []
    
    def scrape_article(self, url: str) -> Optional[DocumentCreate]:
        try:
            soup = self._fetch_page(url)
            if not soup:
                return None
            
            title = soup.find('h1')
            if not title:
                return None
            title = self._clean_text(title.get_text())
            
            body_text = ""
            content = soup.find('div', class_='content-details') or soup.find('article')
            if content:
                paragraphs = content.find_all('p')
                body_text = ' '.join([p.get_text() for p in paragraphs])
            
            if not body_text or len(body_text) < 100:
                return None
            body_text = self._clean_text(body_text)
            
            return DocumentCreate(
                title=title,
                body=body_text,
                url=url,
                date=datetime.utcnow(),
                language=self.language,
                metadata=DocumentMetadata(
                    tokens_count=len(body_text.split()),
                    source=self.site_name
                )
            )
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return None


class BanglaTribuneScraper(BaseScraper):
    """Bangla Tribune - banglatribune.com"""
    
    def __init__(self):
        super().__init__("Bangla Tribune", "https://www.banglatribune.com", "bn")
        self.latest_url = f"{self.base_url}/latest"
    
    def get_article_links(self, max_links: int = 10) -> List[str]:
        try:
            soup = self._fetch_page(self.latest_url)
            if not soup:
                return []
            
            links = []
            for a in soup.find_all('a', href=True):
                href = a.get('href', '')
                if re.search(r'-\d{6,}$', href):
                    full_url = urljoin(self.base_url, href)
                    if full_url not in links:
                        links.append(full_url)
                        if len(links) >= max_links:
                            break
            
            logger.info(f"Found {len(links)} article links from {self.site_name}")
            return links
        except Exception as e:
            logger.error(f"Error getting links from {self.site_name}: {e}")
            return []
    
    def scrape_article(self, url: str) -> Optional[DocumentCreate]:
        try:
            soup = self._fetch_page(url)
            if not soup:
                return None
            
            title = soup.find('h1')
            if not title:
                return None
            title = self._clean_text(title.get_text())
            
            body_text = ""
            article = soup.find('div', class_='article-content') or soup.find('article')
            if article:
                paragraphs = article.find_all('p')
                body_text = ' '.join([p.get_text() for p in paragraphs])
            
            if not body_text or len(body_text) < 100:
                return None
            body_text = self._clean_text(body_text)
            
            return DocumentCreate(
                title=title,
                body=body_text,
                url=url,
                date=datetime.utcnow(),
                language=self.language,
                metadata=DocumentMetadata(
                    tokens_count=len(body_text.split()),
                    source=self.site_name
                )
            )
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return None


class DhakaPostBanglaScraper(BaseScraper):
    """Dhaka Post - dhakapost.com"""
    
    def __init__(self):
        super().__init__("Dhaka Post", "https://www.dhakapost.com", "bn")
        self.latest_url = f"{self.base_url}/latest"
    
    def get_article_links(self, max_links: int = 10) -> List[str]:
        try:
            soup = self._fetch_page(self.latest_url)
            if not soup:
                return []
            
            links = []
            for a in soup.find_all('a', href=True):
                href = a.get('href', '')
                if re.search(r'/\d{6,}$', href) or '/news/' in href:
                    full_url = urljoin(self.base_url, href)
                    if full_url not in links:
                        links.append(full_url)
                        if len(links) >= max_links:
                            break
            
            logger.info(f"Found {len(links)} article links from {self.site_name}")
            return links
        except Exception as e:
            logger.error(f"Error getting links from {self.site_name}: {e}")
            return []
    
    def scrape_article(self, url: str) -> Optional[DocumentCreate]:
        try:
            soup = self._fetch_page(url)
            if not soup:
                return None
            
            title = soup.find('h1')
            if not title:
                return None
            title = self._clean_text(title.get_text())
            
            body_text = ""
            content = soup.find('div', class_='details') or soup.find('article')
            if content:
                paragraphs = content.find_all('p')
                body_text = ' '.join([p.get_text() for p in paragraphs])
            
            if not body_text or len(body_text) < 100:
                return None
            body_text = self._clean_text(body_text)
            
            return DocumentCreate(
                title=title,
                body=body_text,
                url=url,
                date=datetime.utcnow(),
                language=self.language,
                metadata=DocumentMetadata(
                    tokens_count=len(body_text.split()),
                    source=self.site_name
                )
            )
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return None


# Factory function to get all scrapers
def get_all_scrapers():
    """Get all 10 scrapers"""
    return {
        'en': [
            DailyStarScraper(),
            NewAgeScraper(),
            DhakaTribuneScraper(),
            DailySunScraper(),
            NewNationScraper(),
        ],
        'bn': [
            ProthomAloBanglaScraper(),
            BDNews24BanglaScraper(),
            KalerKanthoScraper(),
            BanglaTribuneScraper(),
            DhakaPostBanglaScraper(),
        ]
    }
