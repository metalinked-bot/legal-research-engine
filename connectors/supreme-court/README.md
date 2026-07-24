# Connector: Supreme Court

- **Source:** Supreme Court website (slip opinions) + GovInfo U.S. Reports (official)
- **Authority level:** `official`
- **Code:** `legal_connectors.supreme_court.SupremeCourtConnector` (`source_key: supreme-court`)

## Access

- **Method:** scrape slip-opinion index; bulk U.S. Reports via GovInfo.
- **Formats:** PDF, HTML.
- **Base:** https://www.supremecourt.gov/opinions/opinions.aspx
- **Auth:** none · **Cost:** free · **Rate limits:** be polite

## Coverage & versioning

- Current slip opinions; final official opinions from U.S. Reports.
- Reconcile slip opinions with the later official U.S. Reports version
  (`supersedes_document_id`).

## Implementation notes / TODO

- Split each opinion into syllabus / majority / plurality / concurrence / dissent
  and footnotes for chunking (spec section 7).
- Capture precedential status and outbound citations for the citation graph.
