# Architecture

The Legal Research Engine is a **hybrid legal retrieval platform with a
normalized internal corpus**, exposed through both a REST API and a read-only
MCP server. An LLM is used only for query interpretation and source-grounded
synthesis — never as the system of record.

## Data flow

```text
Official APIs / Bulk Downloads / Court Sources
                    |
             Source Connectors            (connectors/)
                    |
         Raw Document Object Storage       (S3 / MinIO)
                    |
       Parsing and Normalization Workers   (pipelines/)
                    |
      -----------------------------------
      |                |                |
PostgreSQL        OpenSearch        Vector Index
metadata,         BM25, phrase,     semantic
versions, graph   citation search   (pgvector)
      |                |                |
      -------- Retrieval Service --------  (packages/retrieval)
                    |
          Legal Answer Orchestrator        (packages/reranker + LLM)
                    |
        REST API + MCP Server + UI          (apps/)
```

## Component map

| Concern | Location |
| --- | --- |
| Canonical schema (documents, chunks, enums) | `packages/legal-schema` |
| Source catalog + audit metadata | `packages/source-registry` |
| Deterministic citation parsing | `packages/citation-parser` |
| Hybrid retrieval (BM25 + phrase + citation + vector + graph) | `packages/retrieval` |
| Authority-aware reranking | `packages/reranker` |
| Source connectors | `connectors/` (`legal_connectors`) |
| Ingestion pipelines | `pipelines/` (`legal_pipelines`) |
| REST API | `apps/api` (`legal_api`) |
| MCP server | `apps/mcp-server` (`legal_mcp`) |
| Web UI | `apps/web` |
| Evaluation + coverage-gap analysis | `evaluations/` |

## Retrieval pipeline (spec section 8)

```mermaid
flowchart TD
    Q[User query] --> C[1. Classify intent]
    C --> E[2. Extract legal constraints]
    E --> X{Is it a citation?}
    X -->|yes| R3[3. Exact resolution]
    X -->|no| R4[4. Hybrid retrieval]
    R3 --> R4
    R4 --> R5[5. Legal reranking]
    R5 --> R6[6. Grounded answer generation]
    R6 --> R7[7. Verification]
    R7 --> Out[Answer + pinpoint citations]
```

**Hybrid weights (initial, tunable):** 45% keyword/phrase, 25% semantic,
15% authority level, 10% citation relationships, 5% recency
(`packages/retrieval/src/retrieval/service.py::HybridWeights`).

**Reranking order:** controlling jurisdiction → court hierarchy → precedential
status → current validity → requested date → directness → citation frequency →
factual similarity → search relevance
(`packages/reranker/src/reranker/reranker.py`).

## Storage model

- **PostgreSQL** — canonical `LegalDocument` metadata, immutable version chains,
  and the citation graph. `pgvector` holds chunk embeddings.
- **OpenSearch** — BM25, exact phrase, citation, and faceted search over chunks.
- **S3 / MinIO** — preserved original source files (XML/HTML/PDF) with content hashes.
- **Redis** — caching + Celery broker/result backend.

Versioning is append-only: a new version links to the prior one via
`supersedes_document_id` and carries distinct effective dates, so current and
historical law are never conflated.

## Roadmap

Milestones follow spec section 16:

1. **Searchable federal corpus** — schema, U.S. Code + eCFR + SCOTUS ingest,
   citation lookup, keyword search, source passages.
2. **Legal RAG** — semantic retrieval, authority-aware reranking, grounded
   answers, quotation verification, answer-quality tests.
3. **Case-law relationships** — CourtListener + CAP, citation extraction,
   cited-by graph, court hierarchy, experimental treatment signals.
4. **Legislative + regulatory history** — Congress.gov, Statutes at Large,
   Federal Register, Regulations.gov, amendment tracing + version comparison.
5. **Public filings** — RECAP, on-demand PACER, docket/filing search, privacy
   scanning + retrieval-cost approval.
6. **State expansion** — California connector, connector-development guide,
   community-contributed jurisdictions.

## Deployment

Docker Compose runs the full stack locally (`make up`). Kubernetes is optional.
CI (GitHub Actions) runs lint, typecheck, tests, a web build, and scheduled
connector health checks.
