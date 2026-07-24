# Connector: OLRC U.S. Code

- **Source:** Office of the Law Revision Counsel (OLRC) — U.S. Code
- **Authority level:** `official`
- **Code:** `legal_connectors.uscode_olrc.UsCodeOlrcConnector` (`source_key: uscode-olrc`)
- **Registry:** see `packages/source-registry/registry.yaml`

## Access

- **Method:** bulk download (USLM XML). No REST API.
- **Formats:** XML (USLM), also PDF/HTML editions.
- **Base:** https://uscode.house.gov/download/download.shtml
- **Auth:** none · **Cost:** free · **Rate limits:** none (be polite on bulk pulls)

## Coverage & versioning

- Canonical federal statutory structure, section text, statutory notes.
- **Point-in-time:** yes — OLRC publishes prior release points; use them to build
  historical versions (`effective_from` / `effective_to`), never overwriting.

## License / redistribution

U.S. Code is public primary law (not copyrightable). Redistribution permitted.

## Implementation notes / TODO

- Parse USLM XML preserving section/subsection/heading boundaries and notes.
- Track release points and diff titles to emit `discover_updates`.
- Emit one `LegalDocument` per section with nested `DocumentSection`s.
