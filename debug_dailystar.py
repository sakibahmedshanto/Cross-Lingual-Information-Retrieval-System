"""
Debug script to test The Daily Star website structure
"""
import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent

ua = UserAgent()
session = requests.Session()
session.headers.update({
    'User-Agent': ua.random,
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
})

url = "https://www.thedailystar.net/news"

print(f"Fetching: {url}")
response = session.get(url, timeout=30)
print(f"Status: {response.status_code}")

soup = BeautifulSoup(response.content, 'lxml')

# Find all links
all_links = soup.find_all('a', href=True)
print(f"\nTotal links found: {len(all_links)}")

# Filter for news articles
article_links = []
patterns = ['/news/', '/opinion/', '/business/', '/sports/']

for link in all_links:
    href = link.get('href', '')
    if any(pattern in href for pattern in patterns):
        # Count path segments
        path_segments = href.strip('/').split('/')
        
        # Actual articles have more than 2 segments (e.g., news/category/title)
        if len(path_segments) >= 3 and '/topic/' not in href:
            full_url = href if href.startswith('http') else f"https://www.thedailystar.net{href}"
            if full_url not in article_links:
                article_links.append(full_url)

print(f"Article links found: {len(article_links)}")
print("\nFirst 10 article links:")
for i, link in enumerate(article_links[:10], 1):
    print(f"{i}. {link}")

# Let's also check what sections are available
print("\n\n=== Checking page sections ===")
sections = soup.find_all(['article', 'div'], class_=True)
print(f"Found {len(sections)} sections with classes")

# Print unique class names
class_names = set()
for section in sections[:50]:
    classes = section.get('class', [])
    for cls in classes:
        class_names.add(cls)

print(f"\nSome class names found:")
for cls in sorted(list(class_names))[:20]:
    print(f"  - {cls}")
