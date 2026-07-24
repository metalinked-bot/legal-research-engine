"""The search chunk model (spec section 7).

Legal documents are split into legally meaningful units, never arbitrary
fixed-length fragments alone. Every chunk retains enough metadata that a model
can reconstruct the *complete* source location before citing it -- a hard
requirement of the platform (a model must never cite a chunk it cannot locate).
"""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field

from .enums import (
    ChunkType,
    CourtLevel,
    DocumentType,
    OpinionPart,
    PrecedentialStatus,
)


class SearchChunk(BaseModel):
    """An indexed, retrievable unit of a document.

    Carries both the text and the full provenance needed for pinpoint citation
    and for the reranker's authority ordering.
    """

    chunk_id: str = Field(description="Stable id, unique across the corpus.")
    document_id: str = Field(description="Parent document id (spec: 'Parent document').")
    chunk_type: ChunkType

    text: str
    context_before: str | None = Field(default=None, description="Surrounding context.")
    context_after: str | None = None

    # Exact location within the parent document.
    citation: str | None = Field(default=None, description="Exact citation for this chunk.")
    pin_cite: str | None = Field(default=None, description="Page / paragraph / subsection.")
    heading_path: list[str] = Field(default_factory=list)
    page: int | None = None
    paragraph: int | None = None
    line: int | None = Field(default=None, description="Transcript line, when applicable.")
    opinion_part: OpinionPart | None = None

    # Denormalized document metadata for filtering + reranking without a join.
    document_type: DocumentType
    jurisdiction: str
    court: str | None = None
    court_level: CourtLevel = CourtLevel.NOT_APPLICABLE
    precedential_status: PrecedentialStatus = PrecedentialStatus.UNKNOWN
    issued_at: date | None = None
    effective_from: date | None = None
    effective_to: date | None = None

    # Retrieval payloads.
    embedding: list[float] | None = Field(
        default=None, description="Dense vector; populated by the indexing pipeline."
    )
    source_type: str | None = Field(default=None, description="Source authority level.")
    official_url: str | None = None

    def is_effective_on(self, as_of: date | None) -> bool:
        """Return True if this chunk's text was effective on ``as_of``.

        Used to avoid silently mixing current and historical law (spec section 17).
        A ``None`` bound is treated as open-ended.
        """

        if as_of is None:
            return True
        if self.effective_from and as_of < self.effective_from:
            return False
        if self.effective_to and as_of > self.effective_to:
            return False
        return True
