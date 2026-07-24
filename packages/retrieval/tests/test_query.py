from datetime import date

from retrieval import QueryIntent, RetrievalService, classify_and_extract


def test_bare_citation_forces_lookup() -> None:
    req = classify_and_extract("18 U.S.C. 1030")
    assert req.intent is QueryIntent.CITATION_LOOKUP
    assert req.constraints.known_citations
    assert req.constraints.known_citations[0].normalized == "18 U.S.C. 1030"


def test_historical_intent_and_as_of() -> None:
    req = classify_and_extract("What did 47 U.S.C. 230 say as of 2018?", as_of=date(2018, 1, 1))
    assert req.intent is QueryIntent.HISTORICAL_LAW
    assert req.constraints.as_of == date(2018, 1, 1)


def test_service_returns_empty_on_stub_backends() -> None:
    req = classify_and_extract("reasonable expectation of privacy")
    hits = RetrievalService().retrieve(req)
    assert hits == []
