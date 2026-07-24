"""eCFR connector (stub).

Current and point-in-time regulatory text. IMPORTANT: the eCFR is not the
official legal edition; normalized documents must carry
``SourceType.OFFICIAL_HISTORICAL`` and surface that status to users
(spec section 4). See connectors/ecfr/README.md.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime
from typing import Any

from legal_schema import LegalDocument

from .base import LegalSourceConnector, RawDocument


class EcfrConnector(LegalSourceConnector):
    source_key = "ecfr"

    def discover_updates(self, since: datetime | None) -> Iterable[str]:
        # TODO: use /api/versioner/v1/versions to find titles changed since `since`.
        return []

    def fetch_document(self, source_id: str) -> RawDocument:
        # TODO: fetch full or point-in-time XML via /api/versioner/v1/full/{date}/...
        raise NotImplementedError("ecfr fetch not implemented")

    def parse_document(self, raw_document: RawDocument) -> dict[str, Any]:
        raise NotImplementedError("ecfr parse not implemented")

    def normalize_document(self, parsed_document: dict[str, Any]) -> LegalDocument:
        # TODO: set effective_from to the requested point-in-time date.
        raise NotImplementedError("ecfr normalize not implemented")
