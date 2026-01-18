"""
Web scraping services for news sites
"""

from .base_scraper import BaseScraper
from .english_scrapers import DailyStarScraper

__all__ = [
    "BaseScraper",
    "DailyStarScraper",
]
