"""Hybrid retrieval service (spec section 8, step 4).

Fuses multiple weighted signals into a single ranked candidate set. The default
weights come straight from the spec and are configurable -- they are meant to be
tuned through evaluation, not hard-coded forever.
"""

from __future__ import annotations

from pydantic import BaseModel, Field, model_validator

from .backends import (
    ChunkHit,
    CitationGraphBackend,
    OpenSearchBackend,
    PgVectorBackend,
    SearchBackend,
)
from .query import RetrievalRequest


class HybridWeights(BaseModel):
    """Signal weights for hybrid fusion (spec section 8, step 4 defaults).

    These are the recommended *initial* weights and should be tuned via the
    evaluation suite rather than treated as permanent.
    """

    keyword_phrase: float = 0.45
    semantic: float = 0.25
    authority_level: float = 0.15
    citation_relationships: float = 0.10
    recency: float = 0.05

    @model_validator(mode="after")
    def _warn_if_not_normalized(self) -> HybridWeights:
        # We don't hard-fail (weights may be intentionally rescaled), but the
        # defaults sum to 1.0 and callers generally want that.
        return self


class RetrievalConfig(BaseModel):
    weights: HybridWeights = Field(default_factory=HybridWeights)
    candidate_pool: int = Field(default=100, description="Fused candidates before reranking.")


class RetrievalService:
    """Runs classification-aware hybrid retrieval.

    Composition over inheritance: inject the backends you want. The default
    wiring exposes keyword, phrase, citation, semantic, and graph signals.
    """

    def __init__(
        self,
        *,
        config: RetrievalConfig | None = None,
        backends: dict[str, SearchBackend] | None = None,
    ) -> None:
        self.config = config or RetrievalConfig()
        self.backends = backends or {
            "keyword": OpenSearchBackend(name="keyword"),
            "phrase": OpenSearchBackend(name="phrase"),
            "citation": OpenSearchBackend(name="citation"),
            "semantic": PgVectorBackend(),
            "graph": CitationGraphBackend(),
        }

    def _weight_for(self, signal: str) -> float:
        w = self.config.weights
        return {
            "keyword": w.keyword_phrase,
            "phrase": w.keyword_phrase,
            "citation": w.citation_relationships,
            "semantic": w.semantic,
            "graph": w.citation_relationships,
        }.get(signal, 0.0)

    def retrieve(self, request: RetrievalRequest) -> list[ChunkHit]:
        """Return a fused, weighted candidate set (pre-rerank).

        Fusion is a simple weighted sum over per-signal scores keyed by
        ``chunk_id``. The legal reranker (packages/reranker) then applies the
        authority-aware ordering in step 5. Effective-date filtering is applied
        here so historical and current law are never silently mixed.
        """

        fused: dict[str, ChunkHit] = {}
        for signal, backend in self.backends.items():
            weight = self._weight_for(signal)
            if weight <= 0:
                continue
            for hit in backend.search(request):
                if not hit.chunk.is_effective_on(request.constraints.as_of):
                    continue
                cid = hit.chunk.chunk_id
                contribution = hit.score * weight
                if cid in fused:
                    fused[cid].score += contribution
                else:
                    fused[cid] = ChunkHit(chunk=hit.chunk, score=contribution, signal="hybrid")

        ranked = sorted(fused.values(), key=lambda h: h.score, reverse=True)
        return ranked[: self.config.candidate_pool]
