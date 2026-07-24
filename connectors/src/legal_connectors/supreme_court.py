"""Supreme Court connector (stub).

Current slip opinions from the Court plus final official opinions from U.S.
Reports (via GovInfo). See connectors/supreme-court/README.md.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime
from typing import Any

from legal_schema import LegalDocument

from .base import LegalSourceConnector, RawDocument


class SupremeCourtConnector(LegalSourceConnector):
    source_key = "supreme-court"

    def discover_updates(self, since: datetime | None) -> Iterable[str]:
        # TODO: scrape the slip-opinion index; reconcile with U.S. Reports.
        return []

    def fetch_document(self, source_id: str) -> RawDocument:
        raise NotImplementedError("supreme-court fetch not implemented")

    def parse_document(self, raw_document: RawDocument) -> dict[str, Any]:
        # TODO: split syllabus / majority / concurrence / dissent for chunking.
        raise NotImplementedError("supreme-court parse not implemented")

    def normalize_document(self, parsed_document: dict[str, Any]) -> LegalDocument:
        raise NotImplementedError("supreme-court normalize not implemented")
