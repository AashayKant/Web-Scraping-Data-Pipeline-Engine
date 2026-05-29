from collections.abc import AsyncGenerator
from typing import Any

from motor.motor_asyncio import AsyncIOMotorCollection
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.rate_limiter import AsyncRateLimiter
from app.core.retry_handler import AsyncRetryHandler
from app.database.mongodb import MongoRepository, get_mongo_collection
from app.database.postgres import PostgresRepository, get_postgres_session
from app.scraper.scraper_engine import ScraperEngine


def get_app_settings() -> Settings:
    return get_settings()


def get_rate_limiter(settings: Settings = get_settings()) -> AsyncRateLimiter:
    return AsyncRateLimiter(settings.requests_per_second)


def get_retry_handler(settings: Settings = get_settings()) -> AsyncRetryHandler:
    return AsyncRetryHandler(max_retries=settings.max_retries)


def get_scraper_engine(
    settings: Settings = get_settings(),
    rate_limiter: AsyncRateLimiter | None = None,
    retry_handler: AsyncRetryHandler | None = None,
) -> ScraperEngine:
    return ScraperEngine(
        settings=settings,
        rate_limiter=rate_limiter or AsyncRateLimiter(settings.requests_per_second),
        retry_handler=retry_handler or AsyncRetryHandler(settings.max_retries),
    )


async def get_postgres_repository() -> AsyncGenerator[PostgresRepository, None]:
    async for session in get_postgres_session():
        yield PostgresRepository(session)


def get_mongo_repository() -> MongoRepository:
    collection: AsyncIOMotorCollection[Any] = get_mongo_collection()
    return MongoRepository(collection)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async for session in get_postgres_session():
        yield session
