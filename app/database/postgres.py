from collections.abc import AsyncGenerator

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import get_settings
from app.database.models import Base, ScrapedRecord
from app.pipeline.validator import ValidatedRecord


settings = get_settings()
engine = create_async_engine(settings.postgres_url, pool_pre_ping=True)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def init_postgres() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_postgres_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session


class PostgresRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def insert_records(self, records: list[ValidatedRecord]) -> list[ScrapedRecord]:
        db_records = [
            ScrapedRecord(source_url=str(record.source_url), title=record.title, content=record.content)
            for record in records
        ]
        self.session.add_all(db_records)
        await self.session.commit()
        for record in db_records:
            await self.session.refresh(record)
        return db_records

    async def list_records(self, limit: int = 100, offset: int = 0) -> list[ScrapedRecord]:
        statement = (
            select(ScrapedRecord)
            .order_by(ScrapedRecord.created_at.desc(), ScrapedRecord.id.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self.session.execute(statement)
        return list(result.scalars().all())
