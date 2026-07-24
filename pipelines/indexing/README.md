# Pipeline stage: indexing

Chunk documents into legally meaningful units (spec section 7), compute
embeddings, and upsert into OpenSearch + the vector index. Each chunk retains
full provenance so a model can reconstruct its exact source location.

Code: `legal_pipelines.indexing` (`indexing.chunk_document`, `indexing.index_document`).
