"""Retrieval + answer-quality metrics (spec section 14).

Pure functions over ranked id lists / gold sets so they can be unit-tested and
reused by the harness. Answer-quality metrics that require an LLM or human are
represented as scored inputs the harness aggregates.
"""

from __future__ import annotations

from collections.abc import Sequence


def recall_at_k(retrieved: Sequence[str], relevant: set[str], k: int) -> float:
    """Fraction of relevant items found in the top-k."""

    if not relevant:
        return 0.0
    topk = set(retrieved[:k])
    return len(topk & relevant) / len(relevant)


def reciprocal_rank(retrieved: Sequence[str], relevant: set[str]) -> float:
    """1/rank of the first relevant item (0 if none)."""

    for i, doc_id in enumerate(retrieved, start=1):
        if doc_id in relevant:
            return 1.0 / i
    return 0.0


def mean_reciprocal_rank(
    results: Sequence[tuple[Sequence[str], set[str]]],
) -> float:
    if not results:
        return 0.0
    return sum(reciprocal_rank(r, g) for r, g in results) / len(results)


def exact_citation_resolution_rate(
    resolved: Sequence[bool],
) -> float:
    """Share of citation lookups that resolved to the correct normalized form."""

    if not resolved:
        return 0.0
    return sum(1 for r in resolved if r) / len(resolved)


def controlling_authority_recall(retrieved: Sequence[str], controlling: set[str], k: int) -> float:
    """Recall restricted to authorities marked controlling for the question."""

    return recall_at_k(retrieved, controlling, k)


def hallucinated_authority_rate(cited_ids: Sequence[str], retrieved_ids: set[str]) -> float:
    """Share of cited authorities that were NOT actually retrieved.

    A core safeguard metric (spec section 17): the model must never cite a
    document it did not retrieve. This should be 0.
    """

    if not cited_ids:
        return 0.0
    hallucinated = [c for c in cited_ids if c not in retrieved_ids]
    return len(hallucinated) / len(cited_ids)
