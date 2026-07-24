"""Read-only MCP server for the Legal Research Engine (spec section 10).

Exposes safe, structured retrieval tools + ``law://`` resources that AI clients
(Claude, MCP-compatible IDEs, research agents, local models) can call. Every
tool delegates to the internal REST API -- the MCP server is a thin, guarded
wrapper, NOT the core retrieval architecture.

Run with:  python -m legal_mcp.server
"""

from __future__ import annotations

from typing import Any

import httpx
from citation_parser import resolve_citation as _resolve_citation
from mcp.server.fastmcp import FastMCP

from .config import get_settings
from .security import (
    ToolValidationError,
    clamp_limit,
    require_pacer_approval,
    validate_as_of,
    validate_jurisdiction,
)

settings = get_settings()
mcp = FastMCP("legal-research-engine")


def _client() -> httpx.Client:
    return httpx.Client(base_url=settings.mcp_internal_api_url, timeout=30.0)


def _post(path: str, payload: dict[str, Any]) -> dict[str, Any]:
    try:
        with _client() as client:
            resp = client.post(path, json=payload)
            resp.raise_for_status()
            return resp.json()
    except httpx.HTTPError as exc:  # degrade gracefully; never fabricate results
        return {"error": f"internal API unavailable: {exc}", "results": []}


def _get(path: str) -> dict[str, Any]:
    try:
        with _client() as client:
            resp = client.get(path)
            resp.raise_for_status()
            return resp.json()
    except httpx.HTTPError as exc:
        return {"error": f"internal API unavailable: {exc}"}


# ---- Tools (spec section 10) ---------------------------------------------
@mcp.tool()
def search_authorities(
    query: str,
    jurisdiction: str = "US",
    court_level: list[str] | None = None,
    as_of: str | None = None,
    document_types: list[str] | None = None,
    limit: int = 10,
) -> dict[str, Any]:
    """Search statutes, regulations, and opinions with authority-aware ranking."""

    validate_jurisdiction(jurisdiction)
    validate_as_of(as_of)
    return _post(
        "/v1/search",
        {
            "query": query,
            "jurisdiction": [jurisdiction],
            "document_types": document_types or [],
            "as_of": as_of,
            "limit": clamp_limit(limit),
        },
    )


@mcp.tool()
def resolve_citation(citation: str) -> dict[str, Any]:
    """Deterministically resolve a legal citation (bypasses semantic search)."""

    return _get(f"/v1/citations/{citation}")


@mcp.tool()
def get_document(document_id: str) -> dict[str, Any]:
    """Fetch a single normalized legal document by internal id."""

    return _get(f"/v1/documents/{document_id}")


@mcp.tool()
def get_statute_section(title: str, section: str, as_of: str | None = None) -> dict[str, Any]:
    """Retrieve a U.S. Code section (optionally as of a date)."""

    validate_as_of(as_of)
    return _get(f"/v1/citations/{title} U.S.C. {section}")


@mcp.tool()
def get_regulation_section(
    title: str, part: str, section: str | None = None, as_of: str | None = None
) -> dict[str, Any]:
    """Retrieve a CFR section (optionally as of a date)."""

    validate_as_of(as_of)
    body = f"{part}.{section}" if section else part
    return _get(f"/v1/citations/{title} CFR {body}")


@mcp.tool()
def get_case(citation: str) -> dict[str, Any]:
    """Retrieve a judicial opinion by citation."""

    return _get(f"/v1/citations/{citation}")


@mcp.tool()
def find_citing_cases(
    citation: str,
    court: str | None = None,
    as_of: str | None = None,
    precedential_only: bool = False,
    limit: int = 10,
) -> dict[str, Any]:
    """Find opinions that cite a given authority (citation graph)."""

    validate_as_of(as_of)
    return _post(
        "/v1/search",
        {
            "query": f"cases citing {citation}",
            "document_types": ["opinion"],
            "precedential_only": precedential_only,
            "as_of": as_of,
            "limit": clamp_limit(limit),
        },
    )


@mcp.tool()
def find_cases_interpreting_statute(
    citation: str,
    jurisdiction: str = "US",
    as_of: str | None = None,
    limit: int = 10,
) -> dict[str, Any]:
    """Find opinions interpreting a specific statute/provision."""

    validate_jurisdiction(jurisdiction)
    validate_as_of(as_of)
    return _post(
        "/v1/search",
        {
            "query": f"opinions interpreting {citation}",
            "jurisdiction": [jurisdiction],
            "document_types": ["opinion"],
            "as_of": as_of,
            "limit": clamp_limit(limit),
        },
    )


@mcp.tool()
def compare_versions(
    citation: str, as_of_a: str | None = None, as_of_b: str | None = None
) -> dict[str, Any]:
    """Compare two point-in-time versions of a provision (redline)."""

    validate_as_of(as_of_a)
    validate_as_of(as_of_b)
    return _post("/v1/compare", {"citation": citation, "as_of_a": as_of_a, "as_of_b": as_of_b})


@mcp.tool()
def trace_amendments(citation: str) -> dict[str, Any]:
    """Trace the amendment history of a provision (public laws + effective dates)."""

    parsed = _resolve_citation(citation)
    normalized = parsed.normalized if parsed else citation
    # TODO: resolve to a document id, then walk the version chain.
    return {
        "citation": normalized,
        "amendments": [],
        "note": "amendment tracing requires a populated version history",
    }


@mcp.tool()
def search_docket(query: str, limit: int = 10) -> dict[str, Any]:
    """Search public court filings, transcripts, and filed discovery materials.

    Note: this does not promise comprehensive deposition access (spec section 4).
    """

    return _post(
        "/v1/search",
        {"query": query, "document_types": ["docket", "filing"], "limit": clamp_limit(limit)},
    )


@mcp.tool()
def get_filing(document_id: str, approved: bool = False) -> dict[str, Any]:
    """Retrieve a public court filing.

    If the filing is only available via PACER, retrieval is billed per page and
    requires explicit approval (``approved=true`` and ``PACER_ENABLED``).
    """

    # Public (RECAP-mirrored) filings are retrievable directly; PACER-only
    # documents are gated. The internal API decides which path applies.
    result = _get(f"/v1/documents/{document_id}")
    if result.get("requires_pacer"):
        require_pacer_approval(approved)
    return result


@mcp.tool()
def build_research_packet(
    question: str, jurisdiction: str = "US", as_of: str | None = None
) -> dict[str, Any]:
    """Assemble a structured research packet for a question."""

    validate_jurisdiction(jurisdiction)
    validate_as_of(as_of)
    return _post(
        "/v1/research-packets",
        {"question": question, "jurisdiction": [jurisdiction], "as_of": as_of},
    )


@mcp.tool()
def verify_quote(quote: str, document_id: str, pin_cite: str | None = None) -> dict[str, Any]:
    """Verify a quotation appears verbatim in the cited source."""

    return _post(
        "/v1/quotes/verify",
        {"quote": quote, "document_id": document_id, "pin_cite": pin_cite},
    )


# ---- Resources (spec section 10) -----------------------------------------
# law://us/usc/18/1030, law://us/cfr/29/1604.11, law://us/case/410-us-113,
# law://us/public-law/117-58, law://state/ca/code/civ/1542


@mcp.resource("law://us/usc/{title}/{section}")
def usc_resource(title: str, section: str) -> dict[str, Any]:
    """A U.S. Code section as an addressable resource."""

    return _get(f"/v1/citations/{title} U.S.C. {section}")


@mcp.resource("law://us/cfr/{title}/{part_section}")
def cfr_resource(title: str, part_section: str) -> dict[str, Any]:
    """A CFR section as an addressable resource."""

    return _get(f"/v1/citations/{title} CFR {part_section}")


@mcp.resource("law://us/case/{slug}")
def case_resource(slug: str) -> dict[str, Any]:
    """A judicial opinion (slug like '410-us-113')."""

    parts = slug.split("-")
    if len(parts) == 3 and parts[1] == "us":
        return _get(f"/v1/citations/{parts[0]} U.S. {parts[2]}")
    return {"error": f"unrecognized case slug '{slug}'"}


@mcp.resource("law://us/public-law/{number}")
def public_law_resource(number: str) -> dict[str, Any]:
    """A public law (number like '117-58')."""

    return _get(f"/v1/citations/Pub. L. No. {number}")


@mcp.resource("law://state/{state}/code/{code}/{section}")
def state_code_resource(state: str, code: str, section: str) -> dict[str, Any]:
    """A state statutory section (e.g. law://state/ca/code/civ/1542)."""

    return {
        "state": state,
        "code": code,
        "section": section,
        "note": "state code resources require the state connector corpus",
    }


def main() -> None:
    """Entrypoint: run the MCP server over the configured transport."""

    transport = settings.mcp_transport
    if transport not in {"stdio", "sse"}:
        raise ToolValidationError(f"unsupported MCP_TRANSPORT '{transport}'")
    mcp.run(transport=transport)  # type: ignore[arg-type]


if __name__ == "__main__":
    main()
