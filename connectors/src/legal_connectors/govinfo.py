"""GovInfo connector (stub).

Official government publications: Statutes at Large, annual CFR editions,
USCOURTS opinions, and U.S. Reports. See connectors/govinfo/README.md.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime
from typing import Any

from legal_schema import LegalDocument

from .base import LegalSourceConnector, RawDocument


class GovInfoConnector(LegalSourceConnector):
    source_key = "govinfo"

    def discover_updates(self, since: datetime | None) -> Iterable[str]:
        # TODO: use the GovInfo published/collections API with a lastModified filter.
        return []

    def fetch_document(self, source_id: str) -> RawDocument:
        # TODO: fetch package summary + granule XML/PDF; preserve original bytes.
        raise NotImplementedError("govinfo fetch not implemented")

    def parse_document(self, raw_document: RawDocument) -> dict[str, Any]:
        raise NotImplementedError("govinfo parse not implemented")

    def normalize_document(self, parsed_document: dict[str, Any]) -> LegalDocument:
        raise NotImplementedError("govinfo normalize not implemented")
