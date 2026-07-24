# Legal Research Engine

An **open-source, source-grounded legal research platform**. Ask a legal question in
plain language and receive the controlling and persuasive authorities, the relevant
statutory and regulatory text, an explanation of how they relate, and verifiable links
back to authoritative sources — with every substantive claim tied to an exact passage.

> **This is a research tool, not legal advice, and not a replacement for Westlaw, Lexis,
> or a licensed attorney.** Always verify authorities independently.

---

## What this is

A hybrid legal retrieval platform with a **normalized internal corpus**, exposed through
both a REST API and a read-only **MCP server** so AI clients (Claude, MCP-compatible IDEs,
law-school research agents, local models) can use it as a reusable legal-data layer.

Phase-one scope: **U.S. federal statutes, federal regulations, Supreme Court and lower
federal case law, federal legislative history, and public federal filings**, followed by
**California** as the first state connector.

## Architecture

```text
Official APIs / Bulk Downloads / Court Sources
                    |
             Source Connectors
                    |
         Raw Document Object Storage (S3/MinIO)
                    |
       Parsing and Normalization Workers
                    |
      -----------------------------------
      |                |                |
PostgreSQL        OpenSearch        Vector Index
metadata,         BM25, phrase,     semantic
versions, graph   citation search   retrieval
      |                |                |
      -------- Retrieval Service --------
                    |
          Legal Answer Orchestrator
                    |
        REST API + MCP Server + UI
```

See [docs/architecture.md](docs/architecture.md) for detail.

## Repository layout

```text
apps/         web (Next.js), api (FastAPI), mcp-server (MCP)
packages/     legal-schema, citation-parser, retrieval, reranker, source-registry
connectors/   govinfo, congress, uscode-olrc, ecfr, federal-register, regulations-gov,
              supreme-court, courtlistener, recap, pacer, states/california
pipelines/    ingest, normalize, citation-extraction, versioning, indexing
evaluations/  retrieval + answer quality harness
fixtures/     sample documents + benchmark questions
docs/         architecture, connector guide, safeguards
```

## Tech stack

- **Backend:** Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2 + Alembic
- **Storage:** PostgreSQL (+ `pgvector`), OpenSearch, Redis, S3/MinIO
- **Jobs:** Celery (Redis broker)
- **Frontend:** Next.js (App Router) + TypeScript + Tailwind
- **Interfaces:** REST API + read-only MCP server
- **Tooling:** `uv` (Python workspace), `ruff`, `mypy`, `pytest`

## Quick start

Prerequisites: Docker, `uv`, Node 22+.

```bash
cp .env.example .env

# Full stack (Postgres, OpenSearch, Redis, MinIO, api, mcp, web, worker)
make up

# Or run services individually for development
make install         # uv sync --all-packages
make install-web     # npm install in apps/web
make api             # FastAPI at http://localhost:8000  (docs at /docs)
make web             # Next.js at http://localhost:3000
make mcp             # MCP server over stdio
make worker          # Celery pipeline worker
```

Common tasks: `make lint`, `make typecheck`, `make test`, `make fmt`.

## Status

This repository is a **scaffold**. Schemas, interfaces, API/MCP surfaces, connector
contracts, pipelines, and infra are in place; connector internals, index population,
and LLM synthesis are stubbed with `TODO`s and ready to implement. See the
[development roadmap](docs/architecture.md#roadmap) and per-connector READMEs.

## Data sources & ethics

- Prefers the **highest available authority level** (official/current > official/historical
  > official docket > trusted mirror > secondary) and always displays source status.
- Ingests only **public primary-law text and metadata**. Does **not** ingest proprietary
  annotations (Westlaw headnotes/Key Numbers/KeyCite, Lexis headnotes/Shepard's, treatises).
- PACER is **opt-in and user-initiated**; the system never incurs per-page fees without
  explicit approval and never indexes sealed or access-restricted material.
- See [docs/safeguards.md](docs/safeguards.md) for the non-negotiable product safeguards.

## License

[Apache-2.0](LICENSE). Underlying legal materials are public primary law; see each
connector's README for source-specific terms, attribution, and redistribution notes.
