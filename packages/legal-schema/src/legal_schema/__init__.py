"""legal_schema: canonical Pydantic models shared across the platform.

This package is the single source of truth for the shape of legal data. Every
connector, pipeline, index, API response, and MCP tool result is expressed in
terms of these models.
"""

from __future__ import annotations

from .chunk import SearchChunk
from .citation import NormalizedCitation
from .document import (
    CitationEdge,
    DocumentSection,
    LegalDocument,
    VersionInfo,
)
from .enums import (
    Branch,
    ChunkType,
    CitationType,
    CourtLevel,
    DocumentType,
    OpinionPart,
    PrecedentialStatus,
    SourceType,
    TreatmentSignal,
)

__all__ = [
    "Branch",
    "ChunkType",
    "CitationEdge",
    "CitationType",
    "CourtLevel",
    "DocumentSection",
    "DocumentType",
    "LegalDocument",
    "NormalizedCitation",
    "OpinionPart",
    "PrecedentialStatus",
    "SearchChunk",
    "SourceType",
    "TreatmentSignal",
    "VersionInfo",
]

__version__ = "0.1.0"
