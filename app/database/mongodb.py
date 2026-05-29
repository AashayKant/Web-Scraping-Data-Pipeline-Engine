from datetime import UTC, datetime
from typing import Any

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorCollection

from app.core.config import get_settings
from app.pipeline.validator import ValidatedRecord


settings = get_settings()
mongo_client = AsyncIOMotorClient(settings.mongodb_url)
mongo_database = mongo_client[settings.mongodb_database]


def get_mongo_collection() -> AsyncIOMotorCollection[Any]:
    return mongo_database["scraped_documents"]


async def init_mongodb() -> None:
    collection = get_mongo_collection()
    await collection.create_index("source_url")
    await collection.create_index("title")


class MongoRepository:
    def __init__(self, collection: AsyncIOMotorCollection[Any]) -> None:
        self.collection = collection

    async def insert_documents(self, records: list[ValidatedRecord]) -> int:
        if not records:
            return 0
        documents = [
            {
                "source_url": str(record.source_url),
                "title": record.title,
                "content": record.content,
                "metadata": record.metadata,
                "scraped_at": datetime.now(UTC),
            }
            for record in records
        ]
        result = await self.collection.insert_many(documents, ordered=False)
        return len(result.inserted_ids)
