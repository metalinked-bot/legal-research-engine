# Connector: Congress.gov

- **Source:** Congress.gov API (Library of Congress)
- **Authority level:** `official`
- **Code:** `legal_connectors.congress.CongressConnector` (`source_key: congress`)

## Access

- **Method:** REST API.
- **Formats:** JSON, XML.
- **Base:** https://api.congress.gov/v3 · **Docs:** https://api.congress.gov/
- **Auth:** `api_key` (`CONGRESS_API_KEY`) · **Cost:** free · **Rate limits:** per-key quota

## Coverage & versioning

- Bills, public laws, amendments, committee reports, hearings, summaries, actions,
  treaties, and Congressional Record material for legislative history.
- **Point-in-time:** limited (events are dated; no as-of reconstruction of code).

## License / redistribution

U.S. government works; generally public domain.

## Implementation notes / TODO

- Page endpoints filtering by `fromDateTime` for `discover_updates`.
- Link public laws to Statutes at Large + affected U.S. Code sections for
  amendment tracing.
