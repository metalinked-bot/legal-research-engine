"""Normalized citation model.

Produced by ``packages/citation-parser`` and stored alongside every document so
citation lookups can bypass semantic search and resolve deterministically
(spec section 8, step 3).
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from .enums import CitationType


class NormalizedCitation(BaseModel):
    """A parsed, canonicalized legal citation.

    ``normalized`` is the stable string form used as a lookup key (e.g.
    ``18 U.S.C. 1030`` or ``410 U.S. 113``). ``components`` retains the parsed
    pieces (title, section, volume, reporter, page, etc.) for structured
    queries and for building ``law://`` MCP resource URIs.
    """

    raw: str = Field(description="The citation exactly as it appeared in the source text.")
    normalized: str = Field(description="Canonical, deterministic lookup key.")
    citation_type: CitationType = CitationType.UNKNOWN
    components: dict[str, str] = Field(
        default_factory=dict,
        description="Parsed components, e.g. {'title': '18', 'section': '1030', 'subsection': 'a'}.",
    )
    pin_cite: str | None = Field(
        default=None, description="Pinpoint reference (page, paragraph, or subsection)."
    )
    resource_uri: str | None = Field(
        default=None, description="Corresponding law:// MCP resource URI, when derivable."
    )
    confidence: float = Field(
        default=1.0, ge=0.0, le=1.0, description="Parser confidence in the normalization."
    )
