# Connector: PACER

- **Source:** PACER + PACER Case Locator API
- **Authority level:** `official_docket`
- **Code:** `legal_connectors.pacer.PacerConnector` (`source_key: pacer`)

## Access

- **Method:** REST API (Case Locator for search; document retrieval per case).
- **Formats:** PDF, HTML.
- **Base:** https://pcl.uscourts.gov/pcl/ · **Docs:** https://pacer.uscourts.gov/
- **Auth:** registration required (`PACER_USERNAME` / `PACER_PASSWORD`)
- **Cost:** **per page** · **Enabled by:** `PACER_ENABLED=true`

## Non-negotiable safeguards (spec sections 10 & 17)

- **Opt-in and user-initiated only.** Never continuously mirror.
- **Never incur per-page fees without explicit user approval.** The connector
  raises `PacerAccessError` unless enabled.
- **Never retrieve sealed or access-restricted material.**
- Discovery via the (free) Case Locator is allowed; document retrieval is gated.

## Coverage & versioning

- Federal court records; transcripts generally available after the initial
  90-day period.

## Implementation notes / TODO

- Implement an approval + budgeting step before any billed retrieval.
- Route already-public documents to the RECAP connector first.
