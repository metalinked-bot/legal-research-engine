from legal_pipelines.citation_extraction import extract
from legal_pipelines.indexing import chunk_document
from legal_pipelines.ingest import content_hash
from legal_pipelines.privacy import redact, scan_text
from legal_schema import DocumentType, LegalDocument, SourceType


def test_privacy_scan_and_redact() -> None:
    text = "Contact 555-12-1234 or jane@example.com about the filing."
    result = scan_text(text)
    assert result.has_sensitive
    kinds = {f.kind for f in result.findings}
    assert "ssn" in kinds and "email" in kinds
    redacted = redact(text, result)
    assert "555-12-1234" not in redacted


def test_content_hash_stable() -> None:
    assert content_hash("abc") == content_hash(b"abc")


def test_citation_extraction_task() -> None:
    out = extract.run("d1", "See 18 U.S.C. 1030 and 410 U.S. 113.")
    assert out["document_id"] == "d1"
    assert len(out["citations_out"]) == 2


def test_chunk_document_whole_text() -> None:
    doc = LegalDocument(
        document_id="d1",
        source_id="s1",
        source_name="test",
        source_type=SourceType.OFFICIAL,
        jurisdiction="US",
        document_type=DocumentType.OPINION,
        title="Test",
        text="Some opinion text.",
    )
    chunks = chunk_document(doc)
    assert len(chunks) == 1
    assert chunks[0].document_id == "d1"
