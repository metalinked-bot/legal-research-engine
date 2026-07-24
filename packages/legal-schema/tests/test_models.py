from datetime import date

from legal_schema import (
    CourtLevel,
    DocumentType,
    LegalDocument,
    SearchChunk,
    SourceType,
)
from legal_schema.enums import ChunkType


def test_legal_document_minimal() -> None:
    doc = LegalDocument(
        document_id="us-usc-18-1030",
        source_id="18/1030",
        source_name="uscode-olrc",
        source_type=SourceType.OFFICIAL,
        jurisdiction="US",
        document_type=DocumentType.STATUTE_SECTION,
        title="Fraud and related activity in connection with computers",
        citation="18 U.S.C. 1030",
    )
    assert doc.court_level is CourtLevel.NOT_APPLICABLE
    assert doc.license_notes == "public primary-law source"


def test_chunk_effective_on() -> None:
    chunk = SearchChunk(
        chunk_id="c1",
        document_id="d1",
        chunk_type=ChunkType.STATUTE_SUBSECTION,
        text="Whoever...",
        document_type=DocumentType.STATUTE_SECTION,
        jurisdiction="US",
        effective_from=date(2018, 1, 1),
        effective_to=date(2020, 1, 1),
    )
    assert chunk.is_effective_on(date(2019, 6, 1)) is True
    assert chunk.is_effective_on(date(2017, 1, 1)) is False
    assert chunk.is_effective_on(date(2021, 1, 1)) is False
    assert chunk.is_effective_on(None) is True
