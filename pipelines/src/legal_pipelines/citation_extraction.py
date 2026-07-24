"""Citation-extraction stage: build the citation graph.

Extracts outbound citations from document text and (TODO) resolves them to
internal document ids to populate citations_out / citations_in edges.
"""

from __future__ import annotations

from typing import Any

from citation_parser import extract_citations

from .app import app


@app.task(name="citation_extraction.extract")
def extract(document_id: str, text: str) -> dict[str, Any]:
    """Extract normalized citations from a document's text."""

    citations = extract_citations(text)
    # TODO: resolve each normalized citation to a target document id and write
    # directed edges into Postgres for the citation graph + reranker.
    return {
        "document_id": document_id,
        "citations_out": [c.model_dump(mode="json") for c in citations],
    }
