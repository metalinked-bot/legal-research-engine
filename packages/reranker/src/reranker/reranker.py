"""Authority-aware legal reranking (spec section 8, step 5).

The reranker encodes the priority that legal authority takes over raw search
similarity: a Supreme Court case directly interpreting a provision should
ordinarily rank above a district-court case with higher semantic similarity.

Ordering criteria (highest priority first):
  1. Controlling jurisdiction
  2. Court hierarchy
  3. Precedential status
  4. Current validity
  5. Requested ("as of") date
  6. Directness of discussion
  7. Citation frequency
  8. Factual similarity
  9. Search relevance
"""

from __future__ import annotations

from datetime import date

from legal_schema import CourtLevel, PrecedentialStatus
from pydantic import BaseModel, Field
from retrieval import ChunkHit, RetrievalRequest


class RerankConfig(BaseModel):
    """Tunable weights for each ordering criterion.

    Ordered roughly by the spec priority. Like the retrieval weights, these are
    starting points to be tuned by evaluation.
    """

    controlling_jurisdiction: float = 5.0
    court_hierarchy: float = 4.0
    precedential: float = 3.0
    current_validity: float = 2.5
    requested_date: float = 2.0
    directness: float = 1.5
    citation_frequency: float = 1.0
    factual_similarity: float = 0.75
    search_relevance: float = 0.5


# Higher = more authoritative. Used for the court-hierarchy component.
_COURT_RANK: dict[CourtLevel, float] = {
    CourtLevel.SUPREME: 1.0,
    CourtLevel.FEDERAL_APPELLATE: 0.8,
    CourtLevel.STATE_SUPREME: 0.75,
    CourtLevel.FEDERAL_DISTRICT: 0.55,
    CourtLevel.STATE_APPELLATE: 0.5,
    CourtLevel.FEDERAL_BANKRUPTCY: 0.4,
    CourtLevel.STATE_TRIAL: 0.35,
    CourtLevel.FEDERAL_SPECIALIZED: 0.4,
    CourtLevel.ADMINISTRATIVE: 0.3,
    CourtLevel.NOT_APPLICABLE: 0.6,  # statutes/regs are primary authority
}


class RerankedHit(BaseModel):
    """A hit plus an explainable score breakdown (spec section 9 transparency)."""

    hit: ChunkHit
    score: float
    components: dict[str, float] = Field(default_factory=dict)


class LegalReranker:
    """Deterministic, explainable authority-aware reranker."""

    def __init__(self, config: RerankConfig | None = None) -> None:
        self.config = config or RerankConfig()

    def _controlling(self, hit: ChunkHit, request: RetrievalRequest) -> float:
        wanted = set(request.constraints.jurisdictions)
        if not wanted:
            return 0.5
        juris = hit.chunk.jurisdiction
        if juris in wanted:
            return 1.0
        # A federal authority is persuasive to a federal-circuit query.
        if any(w.startswith("US") and juris.startswith("US") for w in wanted):
            return 0.6
        return 0.1

    def _precedential(self, hit: ChunkHit) -> float:
        return {
            PrecedentialStatus.PUBLISHED: 1.0,
            PrecedentialStatus.PER_CURIAM: 0.8,
            PrecedentialStatus.UNPUBLISHED: 0.3,
            PrecedentialStatus.UNKNOWN: 0.5,
        }.get(hit.chunk.precedential_status, 0.5)

    def _current_validity(self, hit: ChunkHit, as_of: date | None) -> float:
        # Effective on the requested date (or today if none) scores full marks.
        target = as_of or date.today()
        return 1.0 if hit.chunk.is_effective_on(target) else 0.0

    def _requested_date(self, hit: ChunkHit, as_of: date | None) -> float:
        if as_of is None or hit.chunk.issued_at is None:
            return 0.5
        # Prefer authorities decided at or before the requested date.
        return 1.0 if hit.chunk.issued_at <= as_of else 0.2

    def rerank(self, hits: list[ChunkHit], request: RetrievalRequest) -> list[RerankedHit]:
        """Reorder ``hits`` by legal authority, returning explainable scores."""

        as_of = request.constraints.as_of
        c = self.config
        results: list[RerankedHit] = []
        for hit in hits:
            components = {
                "controlling_jurisdiction": c.controlling_jurisdiction
                * self._controlling(hit, request),
                "court_hierarchy": c.court_hierarchy * _COURT_RANK.get(hit.chunk.court_level, 0.5),
                "precedential": c.precedential * self._precedential(hit),
                "current_validity": c.current_validity * self._current_validity(hit, as_of),
                "requested_date": c.requested_date * self._requested_date(hit, as_of),
                # Directness / factual similarity require passage-level signals
                # not yet computed; use the search score as a proxy for now.
                "directness": c.directness * min(hit.score, 1.0),
                "citation_frequency": c.citation_frequency
                * min(len(hit.chunk.heading_path) / 5.0, 1.0),
                "factual_similarity": c.factual_similarity * min(hit.score, 1.0),
                "search_relevance": c.search_relevance * min(hit.score, 1.0),
            }
            results.append(
                RerankedHit(hit=hit, score=sum(components.values()), components=components)
            )

        results.sort(key=lambda r: r.score, reverse=True)
        return results
