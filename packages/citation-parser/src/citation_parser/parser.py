"""Deterministic citation resolution.

``resolve_citation`` turns a raw citation string into a
:class:`legal_schema.NormalizedCitation` with a stable lookup key and, where
possible, a ``law://`` MCP resource URI. ``extract_citations`` scans free text
for all recognizable citations (used by the citation-extraction pipeline to
build the citation graph).
"""

from __future__ import annotations

import re

from legal_schema import CitationType, NormalizedCitation

from . import patterns


def _subsections(raw: str | None) -> list[str]:
    if not raw:
        return []
    return re.findall(r"\(([A-Za-z0-9]+)\)", raw)


def _resolve_usc(m: re.Match[str]) -> NormalizedCitation:
    title = m.group("title")
    section = m.group("section")
    subs = _subsections(m.group("subsections"))
    normalized = f"{title} U.S.C. {section}"
    pin = "".join(f"({s})" for s in subs) or None
    return NormalizedCitation(
        raw=m.group(0).strip(),
        normalized=normalized,
        citation_type=CitationType.USC,
        components={
            "title": title,
            "section": section,
            **({"subsections": ",".join(subs)} if subs else {}),
        },
        pin_cite=pin,
        resource_uri=f"law://us/usc/{title}/{section}",
    )


def _resolve_cfr(m: re.Match[str]) -> NormalizedCitation:
    title = m.group("title")
    part = m.group("part")
    section = m.group("section")
    subs = _subsections(m.group("subsections"))
    body = f"{part}.{section}" if section else part
    normalized = f"{title} CFR {body}"
    return NormalizedCitation(
        raw=m.group(0).strip(),
        normalized=normalized,
        citation_type=CitationType.CFR,
        components={"title": title, "part": part, **({"section": section} if section else {})},
        pin_cite="".join(f"({s})" for s in subs) or None,
        resource_uri=f"law://us/cfr/{title}/{body}",
    )


def _resolve_us_reports(m: re.Match[str]) -> NormalizedCitation:
    volume, page = m.group("volume"), m.group("page")
    normalized = f"{volume} U.S. {page}"
    return NormalizedCitation(
        raw=m.group(0).strip(),
        normalized=normalized,
        citation_type=CitationType.US_REPORTS,
        components={"volume": volume, "reporter": "U.S.", "page": page},
        pin_cite=m.group("pin"),
        resource_uri=f"law://us/case/{volume}-us-{page}",
    )


def _resolve_federal_reporter(m: re.Match[str]) -> NormalizedCitation:
    volume, page = m.group("volume"), m.group("page")
    series = (m.group("series") or "").strip()
    reporter = f"F. {series}".strip() if series else "F."
    ctype = CitationType.FEDERAL_SUPPLEMENT if "Supp" in reporter else CitationType.FEDERAL_REPORTER
    return NormalizedCitation(
        raw=m.group(0).strip(),
        normalized=f"{volume} {reporter} {page}",
        citation_type=ctype,
        components={"volume": volume, "reporter": reporter, "page": page},
        pin_cite=m.group("pin"),
    )


def _resolve_public_law(m: re.Match[str]) -> NormalizedCitation:
    congress, law = m.group("congress"), m.group("law")
    return NormalizedCitation(
        raw=m.group(0).strip(),
        normalized=f"Pub. L. No. {congress}-{law}",
        citation_type=CitationType.PUBLIC_LAW,
        components={"congress": congress, "law": law},
        resource_uri=f"law://us/public-law/{congress}-{law}",
    )


def _resolve_westlaw(m: re.Match[str]) -> NormalizedCitation:
    return NormalizedCitation(
        raw=m.group(0).strip(),
        normalized=f"{m.group('year')} WL {m.group('number')}",
        citation_type=CitationType.WESTLAW,
        components={"year": m.group("year"), "number": m.group("number")},
    )


def _resolve_statutes_at_large(m: re.Match[str]) -> NormalizedCitation:
    return NormalizedCitation(
        raw=m.group(0).strip(),
        normalized=f"{m.group('volume')} Stat. {m.group('page')}",
        citation_type=CitationType.STATUTES_AT_LARGE,
        components={"volume": m.group("volume"), "page": m.group("page")},
    )


def _resolve_federal_register(m: re.Match[str]) -> NormalizedCitation:
    page = m.group("page").replace(",", "")
    return NormalizedCitation(
        raw=m.group(0).strip(),
        normalized=f"{m.group('volume')} FR {page}",
        citation_type=CitationType.FEDERAL_REGISTER,
        components={"volume": m.group("volume"), "page": page},
    )


def _resolve_docket(m: re.Match[str]) -> NormalizedCitation:
    parts = {k: v for k, v in m.groupdict().items() if v}
    return NormalizedCitation(
        raw=m.group(0).strip(),
        normalized=m.group(0).strip(),
        citation_type=CitationType.DOCKET,
        components=parts,
    )


# Ordered by specificity: try the least ambiguous patterns first.
_RESOLVERS: list[tuple[re.Pattern[str], object]] = [
    (patterns.USC, _resolve_usc),
    (patterns.CFR, _resolve_cfr),
    (patterns.PUBLIC_LAW, _resolve_public_law),
    (patterns.WESTLAW, _resolve_westlaw),
    (patterns.STATUTES_AT_LARGE, _resolve_statutes_at_large),
    (patterns.FEDERAL_REGISTER, _resolve_federal_register),
    (patterns.US_REPORTS, _resolve_us_reports),
    (patterns.FEDERAL_REPORTER, _resolve_federal_reporter),
    (patterns.DOCKET, _resolve_docket),
]


def resolve_citation(text: str) -> NormalizedCitation | None:
    """Resolve a single citation string to a normalized form.

    Returns ``None`` if nothing recognizable is found. This is deterministic and
    must run *before* semantic retrieval for citation lookups.
    """

    text = text.strip()
    if not text:
        return None
    for pattern, resolver in _RESOLVERS:
        m = pattern.search(text)
        if m:
            return resolver(m)  # type: ignore[operator]
    return None


def extract_citations(text: str) -> list[NormalizedCitation]:
    """Extract all recognizable citations from a block of text.

    Used to build citations_out edges for the citation graph. TODO: dedupe
    overlapping matches and resolve short forms (id./supra) against nearby
    full citations.
    """

    found: list[NormalizedCitation] = []
    seen: set[str] = set()
    for pattern, resolver in _RESOLVERS:
        for m in pattern.finditer(text):
            cite = resolver(m)  # type: ignore[operator]
            if cite and cite.normalized not in seen:
                seen.add(cite.normalized)
                found.append(cite)
    return found
