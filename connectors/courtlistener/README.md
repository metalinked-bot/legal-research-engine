# Connector: CourtListener

- **Source:** CourtListener (Free Law Project)
- **Authority level:** `trusted_mirror` (must not silently replace an official source)
- **Code:** `legal_connectors.courtlistener.CourtListenerConnector` (`source_key: courtlistener`)

## Access

- **Method:** REST API + bulk.
- **Formats:** JSON, bulk.
- **Base:** https://www.courtlistener.com/api/rest/v4
- **Docs:** https://www.courtlistener.com/help/api/rest/
- **Auth:** `api_key` (`COURTLISTENER_API_TOKEN`) · **Cost:** free · **Rate limits:** per-token

## Coverage & versioning

- Broad federal + state opinions, oral arguments, judges, dockets; RECAP archive.
- **Point-in-time:** n/a.

## License / redistribution

Primarily public-domain opinions; see Free Law Project terms. Attribute the
source and prefer official versions where available.

## Implementation notes / TODO

- Page `/opinions/` ordered by `date_modified` for `discover_updates`.
- Capture precedential status + parallel citations; feed the citation graph.
