from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    postgres_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/scraping_engine",
        alias="POSTGRES_URL",
    )
    mongodb_url: str = Field(default="mongodb://localhost:27017", alias="MONGODB_URL")
    mongodb_database: str = Field(default="scraping_engine", alias="MONGODB_DATABASE")
    requests_per_second: float = Field(default=2.0, alias="REQUESTS_PER_SECOND", gt=0)
    max_retries: int = Field(default=3, alias="MAX_RETRIES", ge=0)
    scrape_concurrency: int = Field(default=3, alias="SCRAPE_CONCURRENCY", ge=1)
    page_load_timeout_ms: int = Field(default=30000, alias="PAGE_LOAD_TIMEOUT_MS", ge=1000)
    default_user_agent: str = Field(
        default="Mozilla/5.0 (compatible; WebScrapingDataPipelineEngine/1.0)",
        alias="DEFAULT_USER_AGENT",
    )

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
