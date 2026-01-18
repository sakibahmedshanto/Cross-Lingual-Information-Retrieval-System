from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field


class ScrapingStatus(str, Enum):
    """Scraping job status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class SiteConfig(BaseModel):
    """Configuration for a news site"""
    name: str
    url: str
    language: str
    selectors: Dict[str, str] = Field(default_factory=dict)
    active: bool = True


class ScrapingConfig(BaseModel):
    """Configuration for a scraping job"""
    site_name: str
    language: str
    target_count: int = Field(default=5, description="Number of articles to scrape")
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    categories: Optional[List[str]] = None


class ScrapingJob(BaseModel):
    """Scraping job model"""
    job_id: str
    config: ScrapingConfig
    status: ScrapingStatus = ScrapingStatus.PENDING
    progress: int = Field(default=0, description="Number of documents scraped")
    total: int = Field(default=0, description="Total documents to scrape")
    errors: List[str] = Field(default_factory=list)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    @property
    def progress_percentage(self) -> float:
        """Calculate progress percentage"""
        if self.total == 0:
            return 0.0
        return (self.progress / self.total) * 100


class ScrapingResult(BaseModel):
    """Result of a scraping operation"""
    job_id: str
    success_count: int = 0
    failed_count: int = 0
    failed_urls: List[str] = Field(default_factory=list)
    errors: List[Dict[str, Any]] = Field(default_factory=list)
    duration_seconds: float = 0
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate"""
        total = self.success_count + self.failed_count
        if total == 0:
            return 0.0
        return (self.success_count / total) * 100
