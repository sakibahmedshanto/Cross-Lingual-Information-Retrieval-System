"""Test scraper directly"""
from app.services.scraper.english_scrapers import DailyStarScraper
from app.utils import setup_logger

setup_logger("./logs/test.log", "DEBUG")

scraper = DailyStarScraper()
links = scraper.get_article_links(max_links=10)

print(f"Found {len(links)} links:")
for i, link in enumerate(links, 1):
    print(f"{i}. {link}")
