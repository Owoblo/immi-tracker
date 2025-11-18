from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """Application configuration settings"""

    # Database
    database_url: str = "postgresql://immiuser:immipass@localhost:5432/immitracker"

    # API
    api_title: str = "Immigration Tracker API"
    api_version: str = "1.0.0"
    api_description: str = "API for Canadian immigration and labour market data"

    # CORS
    cors_origins: str = "http://localhost:3000,http://localhost:5173"

    def get_cors_origins(self) -> list:
        """Parse CORS origins from comma-separated string"""
        if self.cors_origins == "*":
            return ["*"]
        return [origin.strip() for origin in self.cors_origins.split(",")]

    # Data sources
    ircc_processing_times_url: str = "https://www.canada.ca/en/immigration-refugees-citizenship/services/application/check-processing-times.html"
    statcan_api_base: str = "https://www150.statcan.gc.ca/t1/wds/rest/"
    open_canada_base: str = "https://open.canada.ca/data/en/dataset/"

    # Scraping settings
    scraper_delay_seconds: int = 2
    max_retries: int = 3
    timeout_seconds: int = 30
    user_agent: str = "ImmiTracker/1.0 (BuildCanada Research; +https://buildcanada.org)"

    # Scheduler
    update_schedule_cron: str = "0 2 * * *"  # Daily at 2 AM

    # Logging
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
