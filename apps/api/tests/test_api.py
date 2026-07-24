from fastapi.testclient import TestClient
from legal_api.main import app

client = TestClient(app)


def test_healthz() -> None:
    r = client.get("/healthz")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_resolve_citation() -> None:
    r = client.get("/v1/citations/18 U.S.C. 1030")
    assert r.status_code == 200
    body = r.json()
    assert body["normalized"] == "18 U.S.C. 1030"
    assert body["resource_uri"] == "law://us/usc/18/1030"


def test_search_returns_meta_with_disclaimer() -> None:
    r = client.post("/v1/search", json={"query": "computer fraud"})
    assert r.status_code == 200
    body = r.json()
    assert "disclaimer" in body["meta"]
    # Empty corpus -> empty authorities + an uncertainty note.
    assert body["authorities"] == []
    assert body["meta"]["uncertainty"]


def test_sources_listed() -> None:
    r = client.get("/v1/sources")
    assert r.status_code == 200
    assert any(s["key"] == "ecfr" for s in r.json())
