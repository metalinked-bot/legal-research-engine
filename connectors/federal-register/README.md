# Connector: Federal Register

- **Source:** FederalRegister.gov API
- **Authority level:** `official` (links to official GovInfo PDF)
- **Code:** `legal_connectors.federal_register.FederalRegisterConnector` (`source_key: federal-register`)

## Access

- **Method:** REST API + bulk.
- **Formats:** JSON, XML.
- **Base:** https://www.federalregister.gov/api/v1
- **Docs:** https://www.federalregister.gov/developers/documentation/api/v1
- **Auth:** none · **Cost:** free · **Rate limits:** be polite

## Coverage & versioning

- Proposed rules, final rules, notices; effective dates and agency metadata.
- Coverage 1994-present.
- **Point-in-time:** n/a (documents are dated events).

## License / redistribution

U.S. government works; generally public domain.

## Implementation notes / TODO

- Query `/documents.json` filtered by `publication_date` for `discover_updates`.
- Preserve the effective date distinctly from the publication date.
- Cross-link final rules to affected CFR sections.
