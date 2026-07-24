from legal_schema import CourtLevel, DocumentType, PrecedentialStatus, SearchChunk
from legal_schema.enums import ChunkType
from reranker import LegalReranker
from retrieval import ChunkHit, classify_and_extract


def _hit(chunk_id: str, court_level: CourtLevel, score: float) -> ChunkHit:
    chunk = SearchChunk(
        chunk_id=chunk_id,
        document_id=chunk_id,
        chunk_type=ChunkType.OPINION_PARAGRAPH,
        text="...",
        document_type=DocumentType.OPINION,
        jurisdiction="US",
        court_level=court_level,
        precedential_status=PrecedentialStatus.PUBLISHED,
    )
    return ChunkHit(chunk=chunk, score=score, signal="hybrid")


def test_supreme_court_outranks_higher_similarity_district() -> None:
    request = classify_and_extract("interpret exceeds authorized access")
    hits = [
        _hit("district", CourtLevel.FEDERAL_DISTRICT, score=0.99),
        _hit("scotus", CourtLevel.SUPREME, score=0.40),
    ]
    ranked = LegalReranker().rerank(hits, request)
    assert ranked[0].hit.chunk.chunk_id == "scotus"
    # Score breakdown is explainable.
    assert "court_hierarchy" in ranked[0].components
