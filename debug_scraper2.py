"""Debug scraper to find the issue"""
import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from urllib.parse import urljoin

ua = UserAgent()
session = requests.Session()
session.headers.update({
    'User-Agent': ua.random,
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
})

url = "https://www.thedailystar.net/news"
base_url = "https://www.thedailystar.net"

response = session.get(url, timeout=30)
soup = BeautifulSoup(response.content, 'lxml')

article_elements = soup.find_all('a', href=True)
print(f"Total links: {len(article_elements)}")

links = []
patterns = ['/news/', '/opinion/', '/business/', '/sports/']

checked_count = 0
for element in article_elements:
    href = element.get('href', '')
    
    # Check if it matches patterns
    has_pattern = any(pattern in href for pattern in patterns)
    
    if has_pattern:
        path_segments = href.strip('/').split('/')
        
        # Debug first few matches
        if checked_count < 10:
            print(f"\nChecked: {href}")
            print(f"  Segments: {len(path_segments)}, List: {path_segments}")
            checked_count += 1
        
        if len(path_segments) >= 3 and '/topic/' not in href:
            full_url = href if href.startswith('http') else urljoin(base_url, href)
            
            if full_url not in links:
                links.append(full_url)
                
                if len(links) >= 10:
                    break

print(f"\n\nFound {len(links)} article links:")
for i, link in enumerate(links[:10], 1):
    print(f"{i}. {link}")
