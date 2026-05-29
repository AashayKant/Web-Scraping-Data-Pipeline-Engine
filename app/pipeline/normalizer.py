from datetime import UTC, datetime
from typing import Any


class DataNormalizer:
    def normalize_many(self, records: list[dict[str, Any]]) -> list[dict[str, Any]]:
        normalized: list[dict[str, Any]] = []
        seen_keys: set[tuple[str, str]] = set()
        for record in records:
            item = self.normalize(record)
            dedupe_key = (item["source_url"], item["title"].casefold())
            if dedupe_key in seen_keys:
                continue
            seen_keys.add(dedupe_key)
            normalized.append(item)
        return normalized

    def normalize(self, record: dict[str, Any]) -> dict[str, Any]:
        metadata = dict(record.get("metadata") or {})
        metadata["normalized_at"] = datetime.now(UTC).isoformat()
        return {
            "source_url": str(record.get("source_url", "")).strip(),
            "title": self._normalize_title(str(record.get("title", ""))),
            "content": self._normalize_content(str(record.get("content", ""))),
            "metadata": metadata,
        }

    def _normalize_title(self, value: str) -> str:
        return " ".join(value.strip().split()).title()

    def _normalize_content(self, value: str) -> str:
        return " ".join(value.strip().split())
