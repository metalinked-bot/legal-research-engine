"""retrieval: hybrid legal retrieval (classification, backends, fusion)."""

from __future__ import annotations

from .backends import (
    ChunkHit,
    CitationGraphBackend,
    OpenSearchBackend,
    PgVectorBackend,
    SearchBackend,
)
from .query import (
    LegalConstraints,
    QueryIntent,
    RetrievalRequest,
    classify_and_extract,
)
from .service import HybridWeights, RetrievalConfig, RetrievalService

__all__ = [
    "ChunkHit",
    "CitationGraphBackend",
    "HybridWeights",
    "LegalConstraints",
    "OpenSearchBackend",
    "PgVectorBackend",
    "QueryIntent",
    "RetrievalConfig",
    "RetrievalRequest",
    "RetrievalService",
    "SearchBackend",
    "classify_and_extract",
]
