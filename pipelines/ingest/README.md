# Pipeline stage: ingest

Pull raw documents from a connector into object storage, preserving the original
bytes with a content hash + retrieval timestamp (spec section 6).

Code: `legal_pipelines.ingest` (`ingest.discover`, `ingest.fetch`).
