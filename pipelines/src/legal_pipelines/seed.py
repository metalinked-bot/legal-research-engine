"""Seed helper: load fixture documents into the local index (stub).

Invoked by ``make seed``. Reads fixtures/sample_documents.json and runs them
through chunking so developers can exercise the pipeline shape without live
connectors. TODO: write chunks to OpenSearch + pgvector once wired.
"""

from __future__ import annotations

import json
from pathlib import Path

from legal_schema import LegalDocument

from .indexing import chunk_document

_FIXTURES = Path(__file__).resolve().parents[3] / "fixtures" / "sample_documents.json"


def main() -> None:
    if not _FIXTURES.exists():
        print(f"no fixtures found at {_FIXTURES}")
        return
    raw = json.loads(_FIXTURES.read_text())
    total_chunks = 0
    for item in raw:
        doc = LegalDocument.model_validate(item)
        chunks = chunk_document(doc)
        total_chunks += len(chunks)
        print(f"{doc.document_id}: {len(chunks)} chunk(s)")
    print(f"done. {len(raw)} document(s), {total_chunks} chunk(s).")
    print("NOTE: chunks were not persisted; wire up OpenSearch + pgvector to index.")


if __name__ == "__main__":
    main()
