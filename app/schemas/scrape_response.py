from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ScrapeResponse(BaseModel):
    job_status: str
    records_scraped: int


class StatusResponse(BaseModel):
    status: str


class ScrapedRecordResponse(BaseModel):
    id: int
    source_url: str
    title: str
    content: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
