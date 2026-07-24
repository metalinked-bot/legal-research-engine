# Evaluations

Retrieval + answer-quality evaluation (spec section 14) and coverage-gap
analysis (spec section 13, Phase 4).

## Run

```bash
uv run python -m evaluations.harness   # retrieval metrics + failure breakdown
uv run python -m evaluations.health    # per-connector health report
uv run pytest evaluations              # metric unit tests
```

## Metrics (`metrics.py`)

- **Retrieval:** recall@5/10/20, MRR, exact-citation resolution rate,
  controlling-authority recall.
- **Safeguards:** hallucinated-authority rate (must be 0 — the model must never
  cite a document it did not retrieve).

## Benchmark set

`fixtures/benchmark_questions.json` covers the spec section 13 Phase 4
categories: exact statutory retrieval, case interpretation, circuit splits,
historical law, regulations, legislative history, court filings, and state law.

Each failed question is attributed to a `FailureCategory` (missing source /
document, parsing, citation resolution, ranking, synthesis, outdated text, or
authority hierarchy) so gaps can be prioritized before and after ingestion.

## Human evaluation

Beyond automated metrics, recruit law students, LRW instructors, law librarians,
and attorneys to review a fixed benchmark. Require **citation-level
verification** — never score on whether an answer merely "sounds correct."
