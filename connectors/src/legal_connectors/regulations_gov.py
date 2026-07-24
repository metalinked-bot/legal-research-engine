"""Regulations.gov connector (stub).

Rulemaking dockets, supporting documents, and public comments. Public comments
can contain personal identifiers, so normalized documents must pass through the
privacy-scan hook before indexing. See connectors/regulations-gov/README.md.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime
from typing import Any

from legal_schema import LegalDocument

from .base import LegalSourceConnector, RawDocument


class RegulationsGovConnector(LegalSourceConnector):
    source_key = "regulations-gov"

    def discover_updates(self, since: datetime | None) -> Iterable[str]:
        # TODO: page /v4/documents filtered by lastModifiedDate.
        return []

    def fetch_document(self, source_id: str) -> RawDocument:
        raise NotImplementedError("regulations-gov fetch not implemented")

    def parse_document(self, raw_document: RawDocument) -> dict[str, Any]:
        raise NotImplementedError("regulations-gov parse not implemented")

    def normalize_document(self, parsed_document: dict[str, Any]) -> LegalDocument:
        raise NotImplementedError("regulations-gov normalize not implemented")
