# Connector: California (first state implementation)

- **Jurisdiction:** `US-CA`
- **Code:**
  - `legal_connectors.california.CaliforniaLegislatureConnector` (`california-legislature`)
  - `legal_connectors.california.CaliforniaCourtsConnector` (`california-courts`)
- Regulations (`california-oal`) tracked in the registry; connector TODO.

## Sources

| Material | Source | Access | Authority |
| --- | --- | --- | --- |
| Constitution, codes, session laws, bills | California Legislative Information | bulk/scrape | official |
| Regulations (CCR) + Regulatory Notice Register | OAL | scrape | official |
| Supreme + Court of Appeal opinions, court rules | California Courts | scrape | official |

- **leginfo:** https://leginfo.legislature.ca.gov (bulk: https://downloads.leginfo.legislature.ca.gov/)
- **OAL:** https://oal.ca.gov/publications/ccr/
- **Courts:** https://www.courts.ca.gov/opinions.htm

## Coverage & versioning

- **Point-in-time:** statutes yes (session history); regulations limited.
- Official state sources are canonical. Cross-check coverage against Open States,
  CourtListener, and the Caselaw Access Project — but do not let a mirror
  silently replace an available official source.

## Why California first

Large body of law, large student population, and a good test for state-specific
connectors. The data architecture is jurisdiction-neutral so other states are
added via new connectors following this same interface.

## Implementation notes / TODO

- Parse leginfo bulk code dumps preserving section boundaries + effective dates.
- Split opinions into structural parts for chunking.
