# Connector: RECAP

- **Source:** RECAP Archive (via CourtListener)
- **Authority level:** `trusted_mirror`
- **Code:** `legal_connectors.recap.RecapConnector` (`source_key: recap`)

## Access

- **Method:** REST API + bulk.
- **Formats:** PDF, JSON.
- **Base:** https://www.courtlistener.com/api/rest/v4
- **Auth:** `api_key` · **Cost:** free · **Rate limits:** per-token

## Coverage & versioning

- Federal filings already publicly mirrored. Prefer RECAP before PACER to avoid
  per-page fees.
- **Point-in-time:** n/a.

## Privacy

Filings may contain personal identifiers. Documents MUST pass the privacy-scan
hook before indexing. Never index sealed/restricted material.

## Implementation notes / TODO

- Query docket + document endpoints for new filings.
- Record docket number, party info, and document type.
