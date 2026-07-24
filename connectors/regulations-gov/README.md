# Connector: Regulations.gov

- **Source:** Regulations.gov API (GSA)
- **Authority level:** `official_docket`
- **Code:** `legal_connectors.regulations_gov.RegulationsGovConnector` (`source_key: regulations-gov`)

## Access

- **Method:** REST API.
- **Formats:** JSON.
- **Base:** https://api.regulations.gov/v4 · **Docs:** https://open.gsa.gov/api/regulationsgov/
- **Auth:** `api_key` (`REGULATIONS_GOV_API_KEY`) · **Cost:** free · **Rate limits:** per-key quota

## Coverage & versioning

- Rulemaking dockets, supporting documents, public comments.
- **Point-in-time:** n/a.

## Privacy

Public comments frequently contain personal identifiers. Documents MUST pass the
normalization privacy-scan hook before indexing (spec section 13, Phase 5).

## Implementation notes / TODO

- Page `/v4/documents` filtered by `lastModifiedDate` for `discover_updates`.
