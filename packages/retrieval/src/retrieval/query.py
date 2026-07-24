"""Query classification, constraint extraction, and retrieval request models.

Implements the front of the search pipeline (spec section 8, steps 1-2). The
actual NLP/LLM classification is stubbed; the shapes and heuristics are real so
the rest of the pipeline can be built and tested against them.
"""

from __future__ import annotations

from datetime import date
from enum import StrEnum

from citation_parser import resolve_citation
from legal_schema import DocumentType, NormalizedCitation
from pydantic import BaseModel, Field


class QueryIntent(StrEnum):
    """What the user is asking for (spec section 8, step 1)."""

    CITATION_LOOKUP = "citation_lookup"
    STATUTORY_INTERPRETATION = "statutory_interpretation"
    CASE_LAW_RESEARCH = "case_law_research"
    HISTORICAL_LAW = "historical_law"
    CURRENT_LAW = "current_law"
    JURISDICTION_COMPARISON = "jurisdiction_comparison"
    LEGISLATIVE_HISTORY = "legislative_history"
    FILING_DOCKET_RESEARCH = "filing_docket_research"
    GENERAL_EXPLANATION = "general_explanation"


class LegalConstraints(BaseModel):
    """Structured constraints extracted from the query (spec section 8, step 2)."""

    jurisdictions: list[str] = Field(default_factory=list, description="e.g. ['US', 'US-9'].")
    courts: list[str] = Field(default_factory=list)
    court_levels: list[str] = Field(default_factory=list)
    as_of: date | None = Field(default=None, description="Point-in-time 'as of' date.")
    legal_subjects: list[str] = Field(default_factory=list)
    document_types: list[DocumentType] = Field(default_factory=list)
    known_citations: list[NormalizedCitation] = Field(default_factory=list)
    required_authority_level: str | None = None
    controlling_only: bool = False


class RetrievalRequest(BaseModel):
    """A fully-formed retrieval request."""

    query: str
    intent: QueryIntent = QueryIntent.GENERAL_EXPLANATION
    constraints: LegalConstraints = Field(default_factory=LegalConstraints)
    limit: int = Field(default=20, ge=1, le=100)
    include_passages: bool = True
    precedential_only: bool = False


def classify_and_extract(query: str, as_of: date | None = None) -> RetrievalRequest:
    """Best-effort query classification + constraint extraction.

    Deterministic heuristics only (no LLM in the scaffold). If the query is a
    bare citation, intent is forced to CITATION_LOOKUP so exact resolution runs
    before any semantic retrieval (spec section 8, step 3).

    TODO: replace heuristics with an LLM classifier + NER for jurisdictions,
    courts, subjects, and dates while keeping this deterministic fast-path.
    """

    constraints = LegalConstraints(as_of=as_of)
    cite = resolve_citation(query)
    if cite is not None:
        constraints.known_citations = [cite]
        # A query that is essentially just a citation is a lookup.
        if len(query.strip()) <= len(cite.raw) + 4:
            return RetrievalRequest(
                query=query, intent=QueryIntent.CITATION_LOOKUP, constraints=constraints
            )

    lowered = query.lower()
    intent = QueryIntent.GENERAL_EXPLANATION
    if any(k in lowered for k in ("as of", "did it say", "version", "back then")):
        intent = QueryIntent.HISTORICAL_LAW
    elif any(k in lowered for k in ("elements", "interpret", "means", "construed")):
        intent = QueryIntent.STATUTORY_INTERPRETATION
    elif any(k in lowered for k in ("circuit split", "circuits", "differ", "compare")):
        intent = QueryIntent.JURISDICTION_COMPARISON
    elif any(k in lowered for k in ("cases interpreting", "opinions", "held", "ruling")):
        intent = QueryIntent.CASE_LAW_RESEARCH
    elif any(k in lowered for k in ("legislative history", "committee report", "bill")):
        intent = QueryIntent.LEGISLATIVE_HISTORY
    elif any(k in lowered for k in ("docket", "filing", "brief", "motion")):
        intent = QueryIntent.FILING_DOCKET_RESEARCH

    return RetrievalRequest(query=query, intent=intent, constraints=constraints)
