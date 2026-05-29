from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.dependencies import get_postgres_repository
from app.database.postgres import PostgresRepository
from app.schemas.scrape_response import ScrapedRecordResponse


router = APIRouter(tags=["data"])


@router.get("/data", response_model=list[ScrapedRecordResponse])
async def get_records(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    postgres_repository: PostgresRepository = Depends(get_postgres_repository),
) -> list[ScrapedRecordResponse]:
    try:
        records = await postgres_repository.list_records(limit=limit, offset=offset)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Unable to retrieve records: {exc}") from exc
    return [ScrapedRecordResponse.model_validate(record) for record in records]
