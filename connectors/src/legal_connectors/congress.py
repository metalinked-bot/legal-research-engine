"""Congress.gov connector (stub).

Bills, public laws, amendments, committee reports, hearings, and the
Congressional Record for legislative history. See connectors/congress/README.md.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime
from typing import Any

from legal_schema import LegalDocument

from .base import LegalSourceConnector, RawDocument


class CongressConnector(LegalSourceConnector):
    source_key = "congress"

    def discover_updates(self, since: datetime | None) -> Iterable[str]:
        # TODO: page the Congress.gov API filtering by fromDateTime.
        return []

    def fetch_document(self, source_id: str) -> RawDocument:
        raise NotImplementedError("congress fetch not implemented")

    def parse_document(self, raw_document: RawDocument) -> dict[str, Any]:
        raise NotImplementedError("congress parse not implemented")

    def normalize_document(self, parsed_document: dict[str, Any]) -> LegalDocument:
        raise NotImplementedError("congress normalize not implemented")
