"""Check response headers and encoding"""
import requests
from fake_useragent import UserAgent

ua = UserAgent()
session = requests.Session()
session.headers.update({
    'User-Agent': ua.random,
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
    'Accept-Encoding': 'gzip, deflate, br',
})

url = "https://www.thedailystar.net/news"
response = session.get(url, timeout=30)

print(f"Status: {response.status_code}")
print(f"Headers: {dict(response.headers)}")
print(f"\nContent-Encoding: {response.headers.get('content-encoding')}")
print(f"Response encoding: {response.encoding}")
print(f"\nContent length (bytes): {len(response.content)}")
print(f"Text length (chars): {len(response.text)}")
print(f"\nFirst 200 chars of text:")
print(repr(response.text[:200]))
