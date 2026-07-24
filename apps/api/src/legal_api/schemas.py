"""Request/response models for the REST API (spec sections 9, 11, 17).

Every substantive response carries the safeguards required by spec section 17:
jurisdiction, an "as of" date, source-status information, supporting authorities,
and an uncertainty statement when research is incomplete.
"""

from __future__ import annotations

from datetime import date

from legal_schema import DocumentType, LegalDocument, SearchChunk, SourceType
from pydantic import BaseModel, Field


class SourceStatus(BaseModel):
    """Source-status badge for a returned authority (spec section 9)."""

    source_name: str
    source_type: SourceType
    official_url: str | None = None
    is_official: bool


class Passage(BaseModel):
    """A quoted supporting passage with a pinpoint (spec section 9)."""

    chunk_id: str
    document_id: str
    citation: str | None = None
    pin_cite: str | None = None
    quote: str
    official_url: str | None = None
    source_status: SourceStatus | None = None


class Authority(BaseModel):
    """A ranked authority in a search or answer result."""

    document_id: str
    title: str
    citation: str | None = None
    court: str | None = None
    court_level: str | None = None
    document_type: DocumentType
    jurisdiction: str
    issued_at: date | None = None
    precedential: bool | None = None
    source_status: SourceStatus
    score: float | None = None
    score_explanation: dict[str, float] | None = Field(
        default=None, description="Reranker component breakdown (transparency)."
    )
    passages: list[Passage] = Field(default_factory=list)


class ResponseMeta(BaseModel):
    """Safeguard metadata attached to every substantive response."""

    jurisdiction: list[str] = Field(default_factory=list)
    as_of: date | None = None
    disclaimer: str
    uncertainty: str | None = Field(
        default=None, description="Set when research is incomplete or conflicting."
    )


# ---- /v1/search ----------------------------------------------------------
class SearchRequest(BaseModel):
    query: str
    jurisdiction: list[str] = Field(default_factory=list, description="e.g. ['US-9'].")
    document_types: list[DocumentType] = Field(default_factory=list)
    as_of: date | None = None
    precedential_only: bool = False
    include_passages: bool = True
    limit: int = Field(default=20, ge=1, le=100)


class SearchResponse(BaseModel):
    query: str
    intent: str
    total: int
    authorities: list[Authority]
    meta: ResponseMeta


# ---- /v1/questions -------------------------------------------------------
class QuestionRequest(BaseModel):
    question: str
    jurisdiction: list[str] = Field(default_factory=list)
    as_of: date | None = None


class AnswerSection(BaseModel):
    """A labeled part of a source-grounded answer (spec section 8, step 6)."""

    label: str  # e.g. "governing_statute", "controlling", "persuasive", "conflicting"
    text: str
    authorities: list[Authority] = Field(default_factory=list)


class QuestionResponse(BaseModel):
    question: str
    issue: str | None = None
    sections: list[AnswerSection]
    citations: list[Authority]
    meta: ResponseMeta


# ---- /v1/compare ---------------------------------------------------------
class CompareRequest(BaseModel):
    citation: str | None = None
    document_id_a: str | None = None
    document_id_b: str | None = None
    as_of_a: date | None = None
    as_of_b: date | None = None


class CompareResponse(BaseModel):
    citation: str | None
    version_a: LegalDocument | None
    version_b: LegalDocument | None
    redline: str | None = Field(default=None, description="Unified diff of the two texts.")
    responsible_public_law: str | None = None
    effective_date: date | None = None
    meta: ResponseMeta


# ---- /v1/research-packets ------------------------------------------------
class ResearchPacketRequest(BaseModel):
    question: str
    jurisdiction: list[str] = Field(default_factory=list)
    as_of: date | None = None


class ResearchPacket(BaseModel):
    issue: str
    search_terms: list[str]
    statutes_and_regulations: list[Authority]
    controlling_cases: list[Authority]
    persuasive_cases: list[Authority]
    quotations: list[Passage]
    unresolved_questions: list[str]
    bibliography: list[str]
    meta: ResponseMeta


# ---- /v1/quotes/verify ---------------------------------------------------
class QuoteVerifyRequest(BaseModel):
    quote: str
    document_id: str
    pin_cite: str | None = None


class QuoteVerifyResponse(BaseModel):
    verified: bool
    document_id: str
    matched_text: str | None = None
    official_url: str | None = None
    message: str | None = None


# ---- shared --------------------------------------------------------------
class CitationResolution(BaseModel):
    raw: str
    normalized: str | None
    citation_type: str
    resource_uri: str | None = None
    document: LegalDocument | None = None
    found: bool


class DocumentHistory(BaseModel):
    document_id: str
    versions: list[LegalDocument]


class CitationList(BaseModel):
    document_id: str
    citations_out: list[Authority] = Field(default_factory=list)
    citations_in: list[Authority] = Field(default_factory=list)


class Chunk(SearchChunk):
    """Alias so the chunk model appears in the OpenAPI schema."""
