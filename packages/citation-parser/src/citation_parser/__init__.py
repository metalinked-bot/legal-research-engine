"""citation_parser: deterministic legal citation parsing and normalization."""

from __future__ import annotations

from .parser import extract_citations, resolve_citation

__all__ = ["extract_citations", "resolve_citation"]
