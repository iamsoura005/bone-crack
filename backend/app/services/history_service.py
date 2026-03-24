"""
History persistence service with JSON fallback and optional Mongo.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional

try:  # pragma: no cover
    from pymongo import MongoClient
except Exception:  # pragma: no cover
    MongoClient = None

from ..core.config import get_settings
from ..schemas.analysis import HistoryEntry
from ..utils.logging import get_logger


class HistoryService:
    """Persist analysis metadata to JSON or MongoDB."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.logger = get_logger("history_service")
        self.mongo_client: Optional["MongoClient"] = None
        if self.settings.mongo_uri and MongoClient:
            try:
                self.mongo_client = MongoClient(self.settings.mongo_uri, serverSelectionTimeoutMS=1000)
                self.mongo_client.server_info()
            except Exception as exc:  # pragma: no cover
                self.logger.warning("Mongo unavailable, falling back to JSON", error=str(exc))
                self.mongo_client = None

    # -- public API -----------------------------------------------------------
    def append_entry(self, entry: HistoryEntry) -> None:
        if self.mongo_client:
            self.mongo_client.radi_ai.history.insert_one(entry.dict())
        else:
            self._append_to_json(entry)

    def list_entries(self, limit: int = 25) -> List[HistoryEntry]:
        if self.mongo_client:
            docs = list(
                self.mongo_client.radi_ai.history.find().sort("created_at", -1).limit(limit)
            )  # pragma: no cover
            return [HistoryEntry(**{**doc, "id": str(doc["id"])}) for doc in docs]
        return self._read_json(limit)

    # -- json helpers ---------------------------------------------------------
    def _append_to_json(self, entry: HistoryEntry) -> None:
        entries = self._read_json()
        entries.insert(0, entry)
        self._write_json(entries[:100])  # cap history size

    def _read_json(self, limit: Optional[int] = None) -> List[HistoryEntry]:
        path = self.settings.history_path
        if not path.exists():
            return []
        with path.open() as handle:
            raw = json.load(handle)
        entries = [HistoryEntry(**entry) for entry in raw]
        if limit:
            entries = entries[:limit]
        return entries

    def _write_json(self, entries: List[HistoryEntry]) -> None:
        path = self.settings.history_path
        payload = [entry.dict() if isinstance(entry, HistoryEntry) else entry for entry in entries]
        with path.open("w") as handle:
            json.dump(payload, handle, default=self._json_serializer, indent=2)

    def _json_serializer(self, value):
        if isinstance(value, datetime):
            return value.isoformat()
        if isinstance(value, Path):
            return str(value)
        return value
