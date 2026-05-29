from app.pipeline.normalizer import DataNormalizer


def test_normalizer_trims_formats_and_deduplicates_records() -> None:
    normalizer = DataNormalizer()

    normalized = normalizer.normalize_many(
        [
            {"source_url": " https://example.com/a ", "title": " sample   title ", "content": " some   content "},
            {"source_url": "https://example.com/a", "title": "Sample Title", "content": "duplicate"},
        ]
    )

    assert len(normalized) == 1
    assert normalized[0]["source_url"] == "https://example.com/a"
    assert normalized[0]["title"] == "Sample Title"
    assert normalized[0]["content"] == "some content"
    assert "normalized_at" in normalized[0]["metadata"]
