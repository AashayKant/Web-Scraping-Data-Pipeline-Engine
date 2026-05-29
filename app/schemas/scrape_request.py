from pydantic import BaseModel, Field, HttpUrl


class ScrapeRequest(BaseModel):
    url: HttpUrl
    pages: int = Field(default=1, ge=1, le=100)
    item_selector: str | None = Field(default=None, min_length=1)
    title_selector: str | None = Field(default=None, min_length=1)
    content_selector: str | None = Field(default=None, min_length=1)
    next_selector: str | None = Field(default=None, min_length=1)
    page_param: str | None = Field(default=None, min_length=1)
    start_page: int = Field(default=1, ge=1)
    headers: dict[str, str] = Field(default_factory=dict)
