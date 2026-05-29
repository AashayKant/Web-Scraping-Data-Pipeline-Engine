from datetime import UTC, datetime
from collections.abc import Iterator
from types import SimpleNamespace
from typing import Any

import pytest
from httpx import ASGITransport, AsyncClient

from app.api.dependencies import get_mongo_repository, get_postgres_repository, get_scraper_engine
from app.main import app


class FakeScraper:
    async def scrape(self, request: Any) -> list[dict[str, Any]]:
        return [
            {
                "source_url": str(request.url),
                "title": " example title ",
                "content": " example content ",
                "metadata": {"page_number": 1},
            }
        ]


class FakePostgresRepository:
    def __init__(self) -> None:
        self.records: list[Any] = []

    async def insert_records(self, records: list[Any]) -> list[Any]:
        self.records.extend(records)
        return []

    async def list_records(self, limit: int = 100, offset: int = 0) -> list[Any]:
        return [
            SimpleNamespace(
                id=1,
                source_url="https://example.com",
                title="Example Title",
                content="Example content",
                created_at=datetime.now(UTC),
            )
        ][offset : offset + limit]


class FakeMongoRepository:
    async def insert_documents(self, records: list[Any]) -> int:
        return len(records)


@pytest.fixture(autouse=True)
def override_dependencies() -> Iterator[None]:
    fake_postgres = FakePostgresRepository()
    app.dependency_overrides[get_scraper_engine] = lambda: FakeScraper()
    app.dependency_overrides[get_postgres_repository] = lambda: fake_postgres
    app.dependency_overrides[get_mongo_repository] = lambda: FakeMongoRepository()
    yield
    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_status_endpoint() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/status")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


@pytest.mark.asyncio
async def test_trigger_scrape_endpoint() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/scrape", json={"url": "https://example.com", "pages": 1})

    assert response.status_code == 200
    assert response.json() == {"job_status": "completed", "records_scraped": 1}


@pytest.mark.asyncio
async def test_get_records_endpoint() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/data")

    assert response.status_code == 200
    assert response.json()[0]["title"] == "Example Title"
