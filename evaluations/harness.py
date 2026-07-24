"""Benchmark harness (spec sections 13 Phase 4 & 14).

Loads the benchmark question set, runs each question through the retrieval
service, and reports retrieval metrics + a failure-category breakdown. Because
the scaffold ships no corpus, running it against empty backends yields zeros and
categorizes everything as a missing-source/document failure -- which is exactly
what a coverage-gap analysis should surface before data is ingested.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from retrieval import RetrievalService, classify_and_extract

from .metrics import mean_reciprocal_rank, recall_at_k

_FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "benchmark_questions.json"


class FailureCategory:
    """Failure categories for coverage-gap analysis (spec section 13, Phase 4)."""

    MISSING_SOURCE = "missing_source"
    MISSING_DOCUMENT = "missing_document"
    PARSING_ERROR = "parsing_error"
    CITATION_RESOLUTION = "citation_resolution_error"
    SEARCH_RANKING = "search_ranking_failure"
    MODEL_SYNTHESIS = "model_synthesis_failure"
    OUTDATED_TEXT = "outdated_text"
    AUTHORITY_HIERARCHY = "incorrect_authority_hierarchy"


@dataclass
class BenchmarkQuestion:
    id: str
    category: str
    question: str
    jurisdiction: list[str] = field(default_factory=list)
    as_of: str | None = None
    relevant_document_ids: list[str] = field(default_factory=list)
    controlling_document_ids: list[str] = field(default_factory=list)


@dataclass
class EvalReport:
    n: int
    recall_at_5: float
    recall_at_10: float
    mrr: float
    failures: dict[str, int]


def load_questions(path: Path | None = None) -> list[BenchmarkQuestion]:
    src = path or _FIXTURES
    data = json.loads(src.read_text())
    return [BenchmarkQuestion(**row) for row in data]


def run(service: RetrievalService | None = None, path: Path | None = None) -> EvalReport:
    service = service or RetrievalService()
    questions = load_questions(path)

    per_question: list[tuple[list[str], set[str]]] = []
    r5: list[float] = []
    r10: list[float] = []
    failures: dict[str, int] = {}

    for q in questions:
        request = classify_and_extract(q.question, as_of=None)
        request.constraints.jurisdictions = q.jurisdiction
        hits = service.retrieve(request)
        retrieved_ids = [h.chunk.document_id for h in hits]
        relevant = set(q.relevant_document_ids)

        per_question.append((retrieved_ids, relevant))
        r5.append(recall_at_k(retrieved_ids, relevant, 5))
        r10.append(recall_at_k(retrieved_ids, relevant, 10))

        if not retrieved_ids:
            failures[FailureCategory.MISSING_DOCUMENT] = (
                failures.get(FailureCategory.MISSING_DOCUMENT, 0) + 1
            )

    return EvalReport(
        n=len(questions),
        recall_at_5=_avg(r5),
        recall_at_10=_avg(r10),
        mrr=mean_reciprocal_rank(per_question),
        failures=failures,
    )


def _avg(xs: list[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


if __name__ == "__main__":
    report = run()
    print(json.dumps(report.__dict__, indent=2))
