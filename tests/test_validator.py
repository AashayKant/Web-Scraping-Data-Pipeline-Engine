from app.pipeline.validator import RecordValidator


def test_validator_skips_invalid_records() -> None:
    validator = RecordValidator()

    records = validator.validate_many(
        [
            {"source_url": "https://example.com", "title": "Title", "content": "Content"},
            {"source_url": "not-a-url", "title": "Bad", "content": "Content"},
            {"source_url": "https://example.com/blank", "title": " ", "content": "Content"},
        ]
    )

    assert len(records) == 1
    assert records[0].title == "Title"
