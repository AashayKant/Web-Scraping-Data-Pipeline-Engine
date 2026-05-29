from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies import get_mongo_repository, get_postgres_repository, get_scraper_engine
from app.database.mongodb import MongoRepository
from app.database.postgres import PostgresRepository
from app.pipeline.normalizer import DataNormalizer
from app.pipeline.parser import DataParser
from app.pipeline.validator import RecordValidator
from app.schemas.scrape_request import ScrapeRequest
from app.schemas.scrape_response import ScrapeResponse, StatusResponse
from app.scraper.scraper_engine import ScraperEngine, ScraperError


router = APIRouter(tags=["scraping"])


@router.post("/scrape", response_model=ScrapeResponse)
async def trigger_scrape(
    request: ScrapeRequest,
    scraper: ScraperEngine = Depends(get_scraper_engine),
    postgres_repository: PostgresRepository = Depends(get_postgres_repository),
    mongo_repository: MongoRepository = Depends(get_mongo_repository),
) -> ScrapeResponse:
    parser = DataParser()
    normalizer = DataNormalizer()
    validator = RecordValidator()

    try:
        raw_records = await scraper.scrape(request)
        parsed_records = parser.parse_many(raw_records)
        normalized_records = normalizer.normalize_many(parsed_records)
        valid_records = validator.validate_many(normalized_records)
        if valid_records:
            await postgres_repository.insert_records(valid_records)
            await mongo_repository.insert_documents(valid_records)
    except ScraperError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Scraping pipeline failed: {exc}") from exc

    return ScrapeResponse(job_status="completed", records_scraped=len(valid_records))


@router.get("/status", response_model=StatusResponse)
async def pipeline_status() -> StatusResponse:
    return StatusResponse(status="healthy")
