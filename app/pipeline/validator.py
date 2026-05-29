from typing import Any

from pydantic import BaseModel, Field, HttpUrl, ValidationError, field_validator


class ValidatedRecord(BaseModel):
    source_url: HttpUrl
    title: str = Field(min_length=1, max_length=512)
    content: str = Field(min_length=1)
    metadata: dict[str, Any] = Field(default_factory=dict)

    @field_validator("title", "content")
    @classmethod
    def reject_blank_text(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("value cannot be blank")
        return stripped


class RecordValidator:
    def validate_many(self, records: list[dict[str, Any]]) -> list[ValidatedRecord]:
        valid_records: list[ValidatedRecord] = []
        for record in records:
            try:
                valid_records.append(ValidatedRecord.model_validate(record))
            except ValidationError:
                continue
        return valid_records
