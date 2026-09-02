---
name: s3-tag-charset-sanitisation
description: S3 object tag values drop characters outside the allowed charset (e.g. parentheses), so an S3 tag can differ from the ES field it mirrors without any real drift
metadata:
  type: reference
  repo: search-infra-connector
---

S3 object-tag values only permit letters, digits, spaces and `+ - = . _ : / @`. Values written from
document metadata are sanitised on the way in, so a tag can legitimately differ from the
Elasticsearch field it mirrors.

Observed 2026-09-01 on `elasticsearch-ingestion-prod`, document
`07989b9b-2689-43cb-9c50-986d35aeb1ee`: ES `document_type` is `Court Documents (US)` while the S3
tag `document_type` is `Court Documents US` — parentheses stripped. Same value, different charset.

**Why:** A naive S3-tag-vs-ES-field string comparison reports metadata drift that does not exist.
This is the same class of false finding as comparing an HLL `cardinality` estimate to an exact count.

**How to apply:** When comparing S3 tags to ES fields, normalise by removing disallowed characters
before declaring a mismatch, or restrict the comparison to charset-safe fields (`@timestamp`,
`company_id`). Related: [[es-alias-existence-probe]].
