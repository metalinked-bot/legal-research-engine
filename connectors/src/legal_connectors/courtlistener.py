"""CourtListener connector (stub).

Federal and state opinions, oral arguments, judges, and dockets from the Free
Law Project. A trusted mirror -- must not silently replace an available official
source. See connectors/courtlistener/README.md.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime
from typing import Any

from legal_schema import LegalDocument

from .base import LegalSourceConnector, RawDocument


class CourtListenerConnector(LegalSourceConnector):
    source_key = "courtlistener"

    def discover_updates(self, since: datetime | None) -> Iterable[str]:
        # TODO: page /api/rest/v4/opinions/ ordered by date_modified.
        return []

    def fetch_document(self, source_id: str) -> RawDocument:
        raise NotImplementedError("courtlistener fetch not implemented")

    def parse_document(self, raw_document: RawDocument) -> dict[str, Any]:
        raise NotImplementedError("courtlistener parse not implemented")

    def normalize_document(self, parsed_document: dict[str, Any]) -> LegalDocument:
        # TODO: capture precedential status + citations for the citation graph.
        raise NotImplementedError("courtlistener normalize not implemented")
