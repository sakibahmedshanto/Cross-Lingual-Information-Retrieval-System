"""
Data models for the CLIR system
"""

from .document import (
    DocumentBase,
    DocumentMetadata,
    DocumentCreate,
    DocumentInDB,
    DocumentResponse,
    DocumentStats
)

from .scraping import (
    ScrapingStatus,
    SiteConfig,
    ScrapingConfig,
    ScrapingJob,
    ScrapingResult
)

__all__ = [
    # Document models
    "DocumentBase",
    "DocumentMetadata",
    "DocumentCreate",
    "DocumentInDB",
    "DocumentResponse",
    "DocumentStats",
    # Scraping models
    "ScrapingStatus",
    "SiteConfig",
    "ScrapingConfig",
    "ScrapingJob",
    "ScrapingResult",
]
