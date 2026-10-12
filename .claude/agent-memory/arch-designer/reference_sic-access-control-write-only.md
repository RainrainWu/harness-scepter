---
name: sic-access-control-write-only
description: search-infra-connector's access_control field is indexed but never queried anywhere, so ACL-shape changes are contract decisions rather than live security changes; the real hazard is an empty list surviving exclude_none on a partial update.
metadata:
  type: reference
  repo: search-infra-connector
---

`access_control` (`domain/type_agnostic_doc.py`, `DocumentMetadataPermission`) is **ingested and
indexed but never queried.** Re-verified 2026-09-25: no ACL filter in either TF-managed search
template under `document_ingestion_infra/static/search_templates/type_agnostic/`, zero references in
`chat-retrieval`, and the only non-model consumer in SIC is the *write* path
(`externals/elasticsearch.py`, `PartialUpdateOption.ACCESS_CONTROL`). The ES mapping is plain
`keyword` with `dynamic: strict` and no `null_value`, so at Lucene level `[]`, `null` and a missing
field are indistinguishable — no `exists` or `terms` query can tell them apart.

**Why it matters:** a proposal that alters what an empty or absent `access_control` *means* cannot
break a live authorization decision, because nothing reads it yet. Frame it as a contract decision
that pre-commits semantics for whoever writes the first filter — not as an incident risk. The first
consumer landing flips this conclusion, so re-grep the two template JSONs and `chat-retrieval` before
asserting either way.

**The genuinely live hazard is application-layer.** The partial-update dump is
`model_dump(by_alias=True, exclude_none=True, include={"access_control"})`, and `[]` survives
`exclude_none` — so an ACL partial update carrying an empty list **overwrites and clears** the stored
ACL. Reachable only via the `partial_update` SQS attribute or the CLI, never live S3 events; see
[[sqs-message-attributes]].

Related: [[sic-error-classification-by-exception-class]] — `ArtifactValidationError` is a
`PermanentIngestionError`, so a document rejected at `model_validate_json` is silently dropped rather
than DLQ'd. That is why a malformed-field hypothesis about upstream data usually has no repo-side
evidence to confirm it.
