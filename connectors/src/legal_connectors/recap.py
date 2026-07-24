"""RECAP connector (stub).

Publicly mirrored federal filings via the RECAP archive (CourtListener). Prefer
RECAP for documents already public before falling back to PACER. Filings must
pass privacy scanning before indexing. See connectors/recap/README.md.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime
from typing import Any

from legal_schema import LegalDocument

from .base import LegalSourceConnector, RawDocument


class RecapConnector(LegalSourceConnector):
    source_key = "recap"

    def discover_updates(self, since: datetime | None) -> Iterable[str]:
        # TODO: query the RECAP docket/document endpoints for new filings.
        return []

    def fetch_document(self, source_id: str) -> RawDocument:
        raise NotImplementedError("recap fetch not implemented")

    def parse_document(self, raw_document: RawDocument) -> dict[str, Any]:
        raise NotImplementedError("recap parse not implemented")

    def normalize_document(self, parsed_document: dict[str, Any]) -> LegalDocument:
        raise NotImplementedError("recap normalize not implemented")
