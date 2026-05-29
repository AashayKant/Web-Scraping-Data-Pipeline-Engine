from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI

from app.api.routes import data, scrape
from app.database.mongodb import init_mongodb
from app.database.postgres import init_postgres


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    await init_postgres()
    await init_mongodb()
    yield


app = FastAPI(
    title="Web Scraping Data Pipeline Engine",
    version="1.0.0",
    description="A modular async web scraping and data pipeline engine.",
    lifespan=lifespan,
)

app.include_router(scrape.router, prefix="/api")
app.include_router(data.router, prefix="/api")
