# Data dictionary (v0.2)

UTF-8 CSV, one header row, no duplicate IDs. Separate multiple IDs with semicolons. Blank ledger headers are valid for a new project. Do not put restricted information in public Git.

| Ledger | Primary ID | Purpose |
|---|---|---|
| search_log.csv | S001 | Search event: database, query, date, filters, hits and notes |
| screening.csv | R001 | One screening decision per record; linked search and source identifier |
| evidence.csv | E001 | Source, exact locator, evidence type, excerpt or summary, context and human check |
| claims.csv | C001 | Precise claim, kind, evidence IDs, human approval and limitations |
| experiments.csv | X001 | Reproducible computation/experiment record and outcome |
| contradictions.csv | D001 | Competing evidence IDs, explanation, status and resolution |
| review_log.csv | V001 | Review finding, severity, status and resolution |

Evidence kinds: primary, secondary, computational, experimental. Claim kinds: observation, interpretation, hypothesis, limitation. Evidence status: pending, verified, rejected. Claim status: pending, approved, rejected. Verification and approval require a human reviewer and ISO date. The validator cannot establish identity or whether verification really occurred. Claims must be reset after any substantive revision. Contradiction and review statuses: open, resolved; resolution required if resolved. A resolved contradiction may remain scientifically unresolved if explicitly represented as a limitation, with human justification. Dates use YYYY-MM-DD. IDs use the indicated prefix plus digits. Evidence source identifiers can be DOI, accession, stable local artifact ID or URL. The exact locator may be a page/table, data row, file path plus checksum, or other reproducible reference.

`evidence.csv` is deliberately used instead of XLSX for readable diffs. It can be opened in a spreadsheet editor; preserve text IDs and UTF-8. Escape formula-like cells when importing into spreadsheet software.

Evidence `verified_digest` and claim `approved_digest` store SHA-256 fingerprints of canonical JSON fields. Claim fingerprints incorporate the sorted set of linked evidence IDs and their content fingerprints. Approval metadata is excluded; substantive text and evidence links are included. Leading/trailing whitespace is normalised. This detects changes to ledger contents, not changes to the source files themselves. See README for the human-only approval procedure and migration.
