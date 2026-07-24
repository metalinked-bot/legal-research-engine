"""Federal Register connector (stub).

Proposed rules, final rules, and notices with effective dates and agency
metadata; links to the official GovInfo PDF. See
connectors/federal-register/README.md.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime
from typing import Any

from legal_schema import LegalDocument

from .base import LegalSourceConnector, RawDocument


class FederalRegisterConnector(LegalSourceConnector):
    source_key = "federal-register"

    def discover_updates(self, since: datetime | None) -> Iterable[str]:
        # TODO: query /api/v1/documents.json filtered by publication_date.
        return []

    def fetch_document(self, source_id: str) -> RawDocument:
        raise NotImplementedError("federal-register fetch not implemented")

    def parse_document(self, raw_document: RawDocument) -> dict[str, Any]:
        raise NotImplementedError("federal-register parse not implemented")

    def normalize_document(self, parsed_document: dict[str, Any]) -> LegalDocument:
        raise NotImplementedError("federal-register normalize not implemented")
