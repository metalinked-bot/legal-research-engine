"""Pluggable retrieval backends.

Each backend returns scored chunk hits for one retrieval signal. The
:class:`~retrieval.service.RetrievalService` fuses them using the configured
weights (spec section 8, step 4). All backends here are stubs that return empty
results until the index is populated by the indexing pipeline.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from legal_schema import SearchChunk
from pydantic import BaseModel

from .query import RetrievalRequest


class ChunkHit(BaseModel):
    """A single scored retrieval result."""

    chunk: SearchChunk
    score: float
    signal: str  # which backend produced this hit


class SearchBackend(ABC):
    """A single retrieval signal (keyword, phrase, citation, or vector)."""

    name: str = "abstract"

    @abstractmethod
    def search(self, request: RetrievalRequest) -> list[ChunkHit]:
        """Return scored hits for the request."""


class OpenSearchBackend(SearchBackend):
    """BM25 + phrase + citation + faceted search over OpenSearch.

    TODO: build the index mapping (analyzers for legal text, keyword fields for
    citations/jurisdiction/court_level/dates) and translate ``request`` into an
    OpenSearch query with metadata filters. Supports ``name`` in
    {"keyword", "phrase", "citation"} to expose distinct weighted signals.
    """

    def __init__(self, client: object | None = None, *, name: str = "keyword") -> None:
        self.client = client
        self.name = name

    def search(self, request: RetrievalRequest) -> list[ChunkHit]:
        # TODO: implement real OpenSearch query. Empty until indexed.
        return []


class PgVectorBackend(SearchBackend):
    """Dense semantic retrieval via pgvector (or OpenSearch kNN).

    TODO: embed the query with EMBEDDING_MODEL and run an ANN search over the
    chunk embeddings, honoring metadata filters and the effective-date window.
    """

    name = "semantic"

    def __init__(
        self, session_factory: object | None = None, embedder: object | None = None
    ) -> None:
        self.session_factory = session_factory
        self.embedder = embedder

    def search(self, request: RetrievalRequest) -> list[ChunkHit]:
        # TODO: implement real vector search. Empty until embeddings exist.
        return []


class CitationGraphBackend(SearchBackend):
    """Citation-graph expansion (spec section 8, step 4).

    Expands the candidate set with authorities cited by / citing the strongest
    initial hits. TODO: traverse the citations_in / citations_out edges stored
    in Postgres.
    """

    name = "graph"

    def __init__(self, session_factory: object | None = None) -> None:
        self.session_factory = session_factory

    def search(self, request: RetrievalRequest) -> list[ChunkHit]:
        # TODO: implement graph expansion over stored citation edges.
        return []
