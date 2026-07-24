# Connector: eCFR

- **Source:** Electronic Code of Federal Regulations
- **Authority level:** `official_historical` (NOT the official legal edition — display status!)
- **Code:** `legal_connectors.ecfr.EcfrConnector` (`source_key: ecfr`)

## Access

- **Method:** REST API + bulk.
- **Formats:** XML, JSON.
- **Base:** https://www.ecfr.gov/api
- **Docs:** https://www.ecfr.gov/developers/documentation/api/v1
- **Auth:** none · **Cost:** free · **Rate limits:** be polite

## Coverage & versioning

- Current and point-in-time regulatory text (roughly 2017-present).
- **Point-in-time:** yes — `/api/versioner/v1/full/{date}/...`. Set
  `effective_from` to the requested date.

## Important status caveat

The eCFR is continuously updated but is **not** the official legal edition. Every
document must be tagged `SourceType.OFFICIAL_HISTORICAL` and the UI must show this.
Use GovInfo annual CFR editions for official verification.

## Implementation notes / TODO

- Use `/api/versioner/v1/versions` to detect changed titles for `discover_updates`.
