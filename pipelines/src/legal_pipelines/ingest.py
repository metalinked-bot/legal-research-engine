"""Ingest stage: pull raw documents from a connector into object storage.

Preserves original source files and stores a content hash + retrieval timestamp
(spec section 6). Emits raw object keys for the normalize stage.
"""

from __future__ import annotations

import hashlib
from datetime import UTC, datetime
from typing import Any

from legal_connectors import get_connector

from .app import app


def content_hash(content: bytes | str) -> str:
    data = content.encode() if isinstance(content, str) else content
    return hashlib.sha256(data).hexdigest()


@app.task(name="ingest.discover")
def discover(source_key: str, since_iso: str | None = None) -> list[str]:
    """Discover source ids new/changed since a timestamp for one connector."""

    connector = get_connector(source_key)
    if connector is None:
        return []
    since = datetime.fromisoformat(since_iso) if since_iso else None
    return list(connector.discover_updates(since))


@app.task(name="ingest.fetch")
def fetch(source_key: str, source_id: str) -> dict[str, Any]:
    """Fetch one document, hash it, and (TODO) store the original in S3."""

    connector = get_connector(source_key)
    if connector is None:
        return {"error": f"unknown connector '{source_key}'"}
    raw = connector.fetch_document(source_id)
    digest = content_hash(raw.content)
    # TODO: upload raw.content to S3_BUCKET_RAW under a deterministic key.
    raw_object_key = f"{source_key}/{source_id}/{digest}"
    return {
        "source_key": source_key,
        "source_id": source_id,
        "content_hash": digest,
        "raw_object_key": raw_object_key,
        "retrieved_at": datetime.now(UTC).isoformat(),
    }
