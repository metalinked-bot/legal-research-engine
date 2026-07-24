"""Normalize stage: parse + normalize raw docs into canonical LegalDocuments.

Runs the connector's parse/normalize/validate lifecycle and applies the privacy
scan (spec section 5 / 13 Phase 5) before anything is handed to indexing.
"""

from __future__ import annotations

from typing import Any

from legal_connectors import get_connector

from .app import app
from .privacy import scan_text


@app.task(name="normalize.process")
def process(source_key: str, source_id: str) -> dict[str, Any]:
    """Fetch -> parse -> normalize -> validate -> privacy-scan one document."""

    connector = get_connector(source_key)
    if connector is None:
        return {"error": f"unknown connector '{source_key}'"}

    raw = connector.fetch_document(source_id)
    parsed = connector.parse_document(raw)
    doc = connector.normalize_document(parsed)
    validation = connector.validate_document(doc)

    privacy = scan_text(doc.text)
    # TODO: for court filings, route sensitive documents to a review queue and
    # redact before indexing rather than indexing raw.
    return {
        "document_id": doc.document_id,
        "valid": validation.ok,
        "issues": [i.model_dump() for i in validation.issues],
        "has_sensitive": privacy.has_sensitive,
        "sensitive_kinds": sorted({f.kind for f in privacy.findings}),
    }
