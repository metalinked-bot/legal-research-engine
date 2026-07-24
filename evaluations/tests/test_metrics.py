from evaluations.harness import load_questions, run
from evaluations.metrics import (
    hallucinated_authority_rate,
    mean_reciprocal_rank,
    recall_at_k,
    reciprocal_rank,
)


def test_recall_at_k() -> None:
    assert recall_at_k(["a", "b", "c"], {"a", "z"}, 5) == 0.5
    assert recall_at_k([], {"a"}, 5) == 0.0


def test_reciprocal_rank_and_mrr() -> None:
    assert reciprocal_rank(["x", "a"], {"a"}) == 0.5
    assert mean_reciprocal_rank([(["a"], {"a"}), (["x", "b"], {"b"})]) == 0.75


def test_hallucination_rate_is_zero_when_all_retrieved() -> None:
    assert hallucinated_authority_rate(["a", "b"], {"a", "b", "c"}) == 0.0
    assert hallucinated_authority_rate(["a", "zzz"], {"a"}) == 0.5


def test_benchmark_loads_and_runs() -> None:
    questions = load_questions()
    assert len(questions) >= 8
    report = run()
    # Empty corpus -> zero recall, and everything logged as missing document.
    assert report.n == len(questions)
    assert report.recall_at_5 == 0.0
