"""The canonical legal document model (spec section 6).

Every source connector normalizes its raw material into a ``LegalDocument`` so
that the rest of the platform (indexing, retrieval, reranking, API, MCP) only
ever deals with one shape.

Versioning requirements (spec section 6):
  * Never overwrite an old statutory or regulatory version.
  * Separate publication date from effective date.
  * Separate a case's filing date from its decision date.
  * Store cryptographic content hashes and retrieval timestamps.
  * Record whether the source is official, unofficial, or mirrored.
"""

from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, Field

from .citation import NormalizedCitation
from .enums import (
    Branch,
    CourtLevel,
    DocumentType,
    OpinionPart,
    PrecedentialStatus,
    SourceType,
)


class DocumentSection(BaseModel):
    """A structural subdivision that preserves boundaries (spec section 7).

    Sections are nested and each carries the heading path needed to reconstruct
    a chunk's exact location within the parent document.
    """

    section_id: str = Field(description="Stable identifier within the document.")
    heading: str | None = None
    heading_path: list[str] = Field(
        default_factory=list, description="Ancestor headings from the document root down."
    )
    citation: str | None = Field(default=None, description="Pinpoint citation for this section.")
    opinion_part: OpinionPart | None = None
    page: int | None = None
    paragraph: int | None = None
    text: str = ""
    children: list[DocumentSection] = Field(default_factory=list)


class CitationEdge(BaseModel):
    """A directed edge in the citation graph."""

    citation: NormalizedCitation
    target_document_id: str | None = Field(
        default=None, description="Resolved internal document id, if known."
    )
    context: str | None = Field(default=None, description="Surrounding text of the citation.")
    treatment: str | None = Field(
        default=None,
        description="Experimental treatment label (e.g. 'distinguished'); verify independently.",
    )


class VersionInfo(BaseModel):
    """Point-in-time version metadata (spec section D / section 6).

    Effective dates are kept distinct from publication/issue dates so the system
    can answer "what did this say on date X" without mixing current and
    historical law.
    """

    effective_from: date | None = None
    effective_to: date | None = None
    supersedes_document_id: str | None = None
    superseded_by_document_id: str | None = None
    amended_by: list[str] = Field(
        default_factory=list, description="Public-law numbers / rules responsible for changes."
    )


class LegalDocument(BaseModel):
    """The normalized object every legal document becomes.

    Mirrors the canonical schema in spec section 6, with typed enums and nested
    structure preserved for faithful chunking and citation.
    """

    document_id: str = Field(description="Stable internal id.")
    source_id: str = Field(description="Source-specific id.")
    source_name: str = Field(description="e.g. 'govinfo', 'courtlistener', 'ecfr'.")
    source_type: SourceType

    jurisdiction: str = Field(description="e.g. 'US', 'US-9', 'US-CA'.")
    branch: Branch | None = None
    document_type: DocumentType

    title: str
    citation: str | None = None
    alternative_citations: list[str] = Field(default_factory=list)

    # Court / opinion metadata (null for statutes and regulations).
    court: str | None = None
    court_level: CourtLevel = CourtLevel.NOT_APPLICABLE
    docket_number: str | None = None
    precedential: bool | None = None
    precedential_status: PrecedentialStatus = PrecedentialStatus.UNKNOWN

    # Dates: keep publication/issue distinct from effective and decision dates.
    issued_at: date | None = Field(default=None, description="Publication / decision date.")
    filed_at: date | None = Field(default=None, description="Case filing date, if applicable.")

    status: str | None = Field(
        default=None, description="e.g. 'published', 'in_force', 'repealed'."
    )
    version: VersionInfo = Field(default_factory=VersionInfo)

    official_url: str | None = None

    text: str = Field(default="", description="Normalized full text.")
    sections: list[DocumentSection] = Field(default_factory=list)

    citations_out: list[CitationEdge] = Field(default_factory=list)
    citations_in: list[CitationEdge] = Field(default_factory=list)

    # Provenance / integrity.
    content_hash: str | None = Field(default=None, description="sha256 of the raw source bytes.")
    retrieved_at: datetime | None = None
    license_notes: str = "public primary-law source"
    raw_object_key: str | None = Field(
        default=None, description="S3 key of the preserved original source file."
    )

    metadata: dict[str, object] = Field(
        default_factory=dict, description="Source-specific extras that don't fit the schema."
    )
