from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.utils import setup_logger

settings = get_settings()
logger = setup_logger(settings.log_file, settings.log_level)

# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Cross-Lingual Information Retrieval System for Bangla and English news",
    debug=settings.debug
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    logger.info(f"Debug mode: {settings.debug}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info(f"Shutting down {settings.app_name}")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to CLIR System API",
        "version": settings.app_version,
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": settings.app_version
    }


# Test endpoint for scraping
@app.get("/test/scrape")
async def test_scrape(count: int = 5):
    """
    Test endpoint to scrape articles from The Daily Star
    
    Args:
        count: Number of articles to scrape (default: 5)
    """
    from app.services.scraper import DailyStarScraper
    
    try:
        logger.info(f"Test scraping {count} articles from The Daily Star")
        
        scraper = DailyStarScraper()
        documents = scraper.scrape_multiple(count=count)
        
        return {
            "status": "success",
            "site": scraper.site_name,
            "requested": count,
            "scraped": len(documents),
            "failed": len(scraper.failed_urls),
            "failed_urls": scraper.failed_urls,
            "documents": [
                {
                    "title": doc.title,
                    "url": doc.url,
                    "date": doc.date.isoformat(),
                    "language": doc.language,
                    "body_length": len(doc.body),
                    "tokens": doc.metadata.tokens_count if doc.metadata else None
                }
                for doc in documents
            ]
        }
        
    except Exception as e:
        logger.error(f"Error in test scraping: {e}")
        return {
            "status": "error",
            "message": str(e)
        }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
