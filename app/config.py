from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Application
    app_name: str = "CLIR System"
    app_version: str = "1.0.0"
    debug: bool = True
    host: str = "0.0.0.0"
    port: int = 8000
    
    # Database
    database_url: str = "sqlite:///./data/clir.db"
    
    # Scraping Settings
    scraping_delay_min: int = 2
    scraping_delay_max: int = 5
    scraping_timeout: int = 30
    scraping_max_retries: int = 3
    scraping_batch_size: int = 5
    
    # Index
    index_dir: str = "./data/index"
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "./logs/clir.log"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
