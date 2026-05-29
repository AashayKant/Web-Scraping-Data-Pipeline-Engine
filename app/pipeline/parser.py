from typing import Any


class DataParser:
    """Converts raw scraper output into pipeline records."""

    def parse_many(self, raw_records: list[dict[str, Any]]) -> list[dict[str, Any]]:
        parsed: list[dict[str, Any]] = []
        for raw in raw_records:
            title = str(raw.get("title", "")).strip()
            content = str(raw.get("content", "")).strip()
            source_url = str(raw.get("source_url", "")).strip()
            if not title and content:
                title = content[:80]
            parsed.append(
                {
                    "source_url": source_url,
                    "title": title,
                    "content": content,
                    "metadata": dict(raw.get("metadata") or {}),
                }
            )
        return parsed
