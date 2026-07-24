# Connector: GovInfo

- **Source:** GovInfo (GPO)
- **Authority level:** `official`
- **Code:** `legal_connectors.govinfo.GovInfoConnector` (`source_key: govinfo`)

## Access

- **Method:** REST API + bulk data; official MCP server in public preview (Jan 2026).
- **Formats:** XML, PDF, JSON, bulk.
- **Base:** https://api.govinfo.gov · **Docs:** https://api.govinfo.gov/docs/
- **Auth:** `api_key` (`GOVINFO_API_KEY`) · **Cost:** free · **Rate limits:** per-key quota

## Coverage & versioning

- Statutes at Large, official annual CFR editions, USCOURTS opinions, U.S. Reports.
- **Point-in-time:** yes (annual editions / dated packages) — use for official
  verification even when eCFR is used for day-to-day regulatory text.

## License / redistribution

U.S. government works; generally public domain. Redistribution permitted.

## Implementation notes / TODO

- Use the collections/published APIs with `lastModified` for `discover_updates`.
- Even though GovInfo offers an MCP server, keep our own normalized index for
  dependable search, versioning, and ranking.
