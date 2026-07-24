# Product safeguards (non-negotiable)

These are hard requirements (spec section 17). They are enforced across the
schema, retrieval pipeline, API, and MCP server, and are covered by evaluation
metrics.

## The system must never

- Invent a legal citation.
- Cite a document it did not retrieve.
- Silently mix current and historical law.
- Present an unofficial source as official.
- Claim that a case remains good law without qualification.
- Treat a district court as binding outside its context.
- Hide conflicts among jurisdictions.
- Provide quotations that cannot be located in the source.
- Charge a user for docket retrieval without explicit approval.
- Index sealed or access-restricted material.
- Describe itself as a replacement for Westlaw, Lexis, or professional legal advice.

## Every answer must include

- Jurisdiction.
- An "as of" date.
- Source-status information.
- Supporting authorities.
- An uncertainty statement when research is incomplete.

## Where these are enforced

| Safeguard | Enforcement point |
| --- | --- |
| No invented citations | Deterministic `citation-parser`; verification step; `hallucinated_authority_rate` metric |
| No citing un-retrieved docs | Answer generation receives only retrieved passages; `evaluations/metrics.py` |
| Current vs historical never mixed | `SearchChunk.is_effective_on` + effective-date filtering in `RetrievalService`; append-only versioning |
| Official vs mirror status shown | `SourceType` on every document; `SourceStatus` in API + `SourceBadge` in UI |
| Quotes must be locatable | `POST /v1/quotes/verify` + MCP `verify_quote`; returns False unless verbatim match |
| No PACER fees without approval | `PacerConnector` raises `PacerAccessError`; MCP `require_pacer_approval` |
| No sealed material | Connector-level rejection; PACER guard; privacy scan |
| Response metadata present | `ResponseMeta` (jurisdiction, as_of, disclaimer, uncertainty) on every substantive response |
| Not a Westlaw/Lexis replacement | Disclaimer in API description, every response `meta`, and the web footer |

## Experimental treatment signals

The platform may surface subsequent-history / treatment signals derived from the
citation graph and treatment phrases, but must **not** advertise that it
"Shepardizes" or "KeyCites." Use language such as:

> Experimental subsequent-history and treatment signals. Verify independently.

## Privacy

Court filings require privacy controls even when public. The normalization
privacy scan (`legal_pipelines.privacy`) detects likely SSNs, financial-account
numbers, dates of birth, emails, and phone numbers; a real deployment must add
name/address/minor detection and human review before indexing filings.
