"""Service layer wiring the retrieval + reranking + citation packages.

This is the internal retrieval API the REST routes and the MCP server both call
(spec section 10: MCP wraps this; it is not the core). It is fully wired but
returns empty result sets until the index is populated, because the scaffold
does not ship a corpus. Every method still returns spec-compliant response
metadata (jurisdiction, as-of, disclaimer, uncertainty).
"""

from __future__ import annotations

from datetime import date

from citation_parser import resolve_citation
from reranker import LegalReranker
from retrieval import RetrievalService, classify_and_extract

from .config import get_settings
from .schemas import (
    Authority,
    CitationResolution,
    ResponseMeta,
    SearchRequest,
    SearchResponse,
)


class LegalService:
    """Facade over the retrieval pipeline used by all API surfaces."""

    def __init__(
        self,
        retrieval: RetrievalService | None = None,
        reranker: LegalReranker | None = None,
    ) -> None:
        self.retrieval = retrieval or RetrievalService()
        self.reranker = reranker or LegalReranker()
        self.settings = get_settings()

    def _meta(
        self,
        jurisdiction: list[str],
        as_of: date | None,
        uncertainty: str | None = None,
    ) -> ResponseMeta:
        return ResponseMeta(
            jurisdiction=jurisdiction,
            as_of=as_of,
            disclaimer=self.settings.legal_disclaimer,
            uncertainty=uncertainty,
        )

    def search(self, req: SearchRequest) -> SearchResponse:
        """Classify, retrieve, and authority-rerank (spec section 8)."""

        request = classify_and_extract(req.query, as_of=req.as_of)
        request.constraints.jurisdictions = req.jurisdiction
        request.constraints.document_types = req.document_types
        request.precedential_only = req.precedential_only
        request.limit = req.limit

        hits = self.retrieval.retrieve(request)
        ranked = self.reranker.rerank(hits, request)[: req.limit]

        authorities = [self._authority_from_reranked(r) for r in ranked]
        uncertainty = (
            None
            if authorities
            else "No indexed authorities matched this query. The corpus may not yet "
            "be populated; verify against an official source."
        )
        return SearchResponse(
            query=req.query,
            intent=request.intent.value,
            total=len(authorities),
            authorities=authorities,
            meta=self._meta(req.jurisdiction, req.as_of, uncertainty),
        )

    def _authority_from_reranked(self, ranked: object) -> Authority:  # pragma: no cover
        # TODO: hydrate full document metadata + passages from Postgres.
        raise NotImplementedError("hydration requires a populated corpus")

    def resolve_citation(self, citation: str) -> CitationResolution:
        """Deterministic citation resolution (spec section 8, step 3)."""

        parsed = resolve_citation(citation)
        if parsed is None:
            return CitationResolution(
                raw=citation, normalized=None, citation_type="unknown", found=False
            )
        # TODO: look up the document by parsed.normalized in Postgres.
        return CitationResolution(
            raw=citation,
            normalized=parsed.normalized,
            citation_type=parsed.citation_type.value,
            resource_uri=parsed.resource_uri,
            document=None,
            found=False,
        )

    def verify_quote(self, quote: str, document_id: str, pin_cite: str | None) -> bool:
        """Verify a quotation against stored source text (spec section 7 & 17).

        TODO: fetch the document text and confirm the quote appears verbatim.
        Until the corpus exists this conservatively returns False so the system
        never asserts a quote it cannot locate.
        """

        return False


_service: LegalService | None = None


def get_service() -> LegalService:
    global _service
    if _service is None:
        _service = LegalService()
    return _service
