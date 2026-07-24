"""OLRC U.S. Code connector (stub).

Canonical federal statutory structure from the Office of the Law Revision
Counsel XML releases. Point-in-time support via prior release points.
See connectors/uscode-olrc/README.md.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime
from typing import Any

from legal_schema import DocumentType, LegalDocument, SourceType
from legal_schema.enums import Branch

from .base import LegalSourceConnector, RawDocument


class UsCodeOlrcConnector(LegalSourceConnector):
    source_key = "uscode-olrc"

    def discover_updates(self, since: datetime | None) -> Iterable[str]:
        # TODO: diff OLRC release points to find changed titles/sections.
        return []

    def fetch_document(self, source_id: str) -> RawDocument:
        # TODO: download the USLM XML for the requested title/section.
        raise NotImplementedError("uscode-olrc fetch not implemented")

    def parse_document(self, raw_document: RawDocument) -> dict[str, Any]:
        # TODO: parse USLM XML preserving section/subsection boundaries + notes.
        raise NotImplementedError("uscode-olrc parse not implemented")

    def normalize_document(self, parsed_document: dict[str, Any]) -> LegalDocument:
        # TODO: map USLM structure onto LegalDocument with effective dates.
        raise NotImplementedError("uscode-olrc normalize not implemented")

    def _template(self) -> LegalDocument:  # pragma: no cover - reference shape
        return LegalDocument(
            document_id="",
            source_id="",
            source_name=self.source_key,
            source_type=SourceType.OFFICIAL,
            jurisdiction="US",
            branch=Branch.LEGISLATIVE,
            document_type=DocumentType.STATUTE_SECTION,
            title="",
        )
