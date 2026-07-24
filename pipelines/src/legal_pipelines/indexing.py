"""Indexing stage: chunk documents and write to the search + vector indexes.

Chunks are legally meaningful units (spec section 7) carrying full provenance so
a model can always reconstruct a chunk's exact source location.
"""

from __future__ import annotations

from typing import Any

from legal_schema import LegalDocument, SearchChunk
from legal_schema.enums import ChunkType

from .app import app


def chunk_document(doc: LegalDocument) -> list[SearchChunk]:
    """Split a document into legally meaningful chunks.

    Minimal reference implementation: one chunk per top-level section, else a
    single whole-document chunk. TODO: type-aware chunking (statute subsections,
    opinion paragraphs by part, footnotes, transcript page/line).
    """

    chunks: list[SearchChunk] = []
    sections = doc.sections or []
    if not sections and doc.text:
        chunks.append(
            SearchChunk(
                chunk_id=f"{doc.document_id}#0",
                document_id=doc.document_id,
                chunk_type=ChunkType.OPINION_SECTION,
                text=doc.text,
                citation=doc.citation,
                document_type=doc.document_type,
                jurisdiction=doc.jurisdiction,
                court=doc.court,
                court_level=doc.court_level,
                precedential_status=doc.precedential_status,
                issued_at=doc.issued_at,
                effective_from=doc.version.effective_from,
                effective_to=doc.version.effective_to,
                official_url=doc.official_url,
                source_type=doc.source_type.value,
            )
        )
    for i, section in enumerate(sections):
        chunks.append(
            SearchChunk(
                chunk_id=f"{doc.document_id}#{i}",
                document_id=doc.document_id,
                chunk_type=ChunkType.STATUTE_SECTION,
                text=section.text,
                citation=section.citation or doc.citation,
                pin_cite=section.citation,
                heading_path=section.heading_path,
                page=section.page,
                paragraph=section.paragraph,
                opinion_part=section.opinion_part,
                document_type=doc.document_type,
                jurisdiction=doc.jurisdiction,
                court=doc.court,
                court_level=doc.court_level,
                precedential_status=doc.precedential_status,
                issued_at=doc.issued_at,
                effective_from=doc.version.effective_from,
                effective_to=doc.version.effective_to,
                official_url=doc.official_url,
                source_type=doc.source_type.value,
            )
        )
    return chunks


@app.task(name="indexing.index_document")
def index_document(document_id: str) -> dict[str, Any]:
    """Load a normalized document, chunk it, embed, and index it.

    TODO: load the document from Postgres, run ``chunk_document``, compute
    embeddings, and upsert into OpenSearch + the vector index.
    """

    return {
        "document_id": document_id,
        "note": "indexing requires the Postgres document store + embedder",
    }
