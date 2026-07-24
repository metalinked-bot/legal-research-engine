# Building a source connector

Every legal source is integrated through a connector implementing the same
interface, so the rest of the platform only ever deals with the canonical
`LegalDocument`.

## The interface

Subclass `legal_connectors.base.LegalSourceConnector` and implement:

```python
class LegalSourceConnector:
    source_key: str  # matches a key in packages/source-registry/registry.yaml

    def discover_updates(self, since): ...      # yield source ids new/changed since `since`
    def fetch_document(self, source_id): ...    # -> RawDocument (preserve original bytes)
    def parse_document(self, raw_document): ...  # -> intermediate dict
    def normalize_document(self, parsed): ...    # -> LegalDocument
    def validate_document(self, document): ...   # base impl enforces invariants; extend it
    def health_report(self): ...                 # override to probe the live source
```

The base class provides `run(since)` which drives the full lifecycle and yields
`(document, validation)` pairs for the ingest pipeline.

## Steps to add a connector

1. **Register the source.** Add a row to
   `packages/source-registry/registry.yaml` with coverage, access, and
   compliance metadata (spec section 13, Phase 1). Set `source_type` to the
   correct authority level.
2. **Create the code module** under `connectors/src/legal_connectors/`
   (underscored filename) and register the class in
   `connectors/src/legal_connectors/__init__.py::CONNECTORS`.
3. **Document it** with a `README.md` in `connectors/<source>/` (hyphenated
   directory) covering source, access method, formats, rate limits, license,
   privacy, and point-in-time support.
4. **Normalize faithfully.** Preserve section/paragraph/page boundaries, store a
   content hash + retrieval timestamp, separate publication from effective
   dates, and keep source-specific identifiers.
5. **Respect authority levels.** A trusted mirror must never silently replace an
   available official source. Surface `source_type` to users.
6. **Handle privacy.** Court filings and public comments must pass the
   normalization privacy-scan hook (`legal_pipelines.privacy`) before indexing.
7. **Add tests + a health probe.** Override `health_report()` to check
   reachability, latest-document freshness, and schema drift (spec section 13,
   Phase 6).

## Authority levels (spec section 4)

`official` > `official_historical` > `official_docket` > `trusted_mirror` >
`secondary`. Prefer the highest available level and always display source status.

## Special handling

- **PACER** is opt-in and billed per page. Never incur fees without explicit
  approval; never retrieve sealed/restricted material. See `connectors/pacer/`.
- **Depositions / discovery** are only retrievable when filed on the docket.
  Do not promise comprehensive deposition access.
- **Proprietary annotations** (Westlaw/Lexis headnotes, Key Numbers, KeyCite,
  Shepard's, treatises) must never be ingested.
