"""California connectors (stub) -- first state implementation.

Covers California statutes/constitution (California Legislative Information),
regulations (California Code of Regulations), and appellate opinions (California
Courts). Official state sources are canonical; Open States / CourtListener / CAP
are cross-checks. See connectors/states/california/README.md.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime
from typing import Any

from legal_schema import LegalDocument

from .base import LegalSourceConnector, RawDocument


class CaliforniaLegislatureConnector(LegalSourceConnector):
    source_key = "california-legislature"

    def discover_updates(self, since: datetime | None) -> Iterable[str]:
        # TODO: diff the leginfo bulk code downloads across releases.
        return []

    def fetch_document(self, source_id: str) -> RawDocument:
        raise NotImplementedError("california-legislature fetch not implemented")

    def parse_document(self, raw_document: RawDocument) -> dict[str, Any]:
        raise NotImplementedError("california-legislature parse not implemented")

    def normalize_document(self, parsed_document: dict[str, Any]) -> LegalDocument:
        raise NotImplementedError("california-legislature normalize not implemented")


class CaliforniaCourtsConnector(LegalSourceConnector):
    source_key = "california-courts"

    def discover_updates(self, since: datetime | None) -> Iterable[str]:
        return []

    def fetch_document(self, source_id: str) -> RawDocument:
        raise NotImplementedError("california-courts fetch not implemented")

    def parse_document(self, raw_document: RawDocument) -> dict[str, Any]:
        raise NotImplementedError("california-courts parse not implemented")

    def normalize_document(self, parsed_document: dict[str, Any]) -> LegalDocument:
        raise NotImplementedError("california-courts normalize not implemented")
