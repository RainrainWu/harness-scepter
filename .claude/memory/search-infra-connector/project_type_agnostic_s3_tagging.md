---
name: project_type_agnostic_s3_tagging
description: Type-agnostic S3 objects are tagged with primary metadata in prod; staging gets tags via S3 replication
metadata: 
  node_type: memory
  type: project
  originSessionId: f5ef02ea-4c4e-4e24-975e-6313f672147b
---

Type-agnostic documents (`type_agnostic/{scheme}/{uuid}.gzip` in the `elasticsearch-ingestion-<env>` bucket) are tagged with primary metadata (`document_type`, `document_sub_type`, `company_id`, `@timestamp`) as S3 object tags.

- Tag content is built by `TypeAgnosticDocument.primary_metadata_tags()` (domain model, omits None, ISO-serialises datetimes); the gateway `S3GatewayV2.tag_type_agnostic_documents` shapes it into S3 `TagSet` and calls `put_object_tagging`.
- Wired as a follow-up call right after `put_type_agnostic_documents` in `infer_typed_documents` (`use_cases/ingestion.py`), so the object exists before tagging.

**Staging relies on replication for tags, not local tagging.** Staging skips `infer_typed_documents` (inference bypass when `is_replicated_from_prod=True`), so it never tags locally. The prod→staging replication role for the elasticsearch-ingestion bucket already grants `s3:GetObjectVersionTagging` (source) + `s3:ReplicateTags` (dest) in `terraform/aws_s3_replication.tf`, and S3 replicates both initial tags and later PutObjectTagging changes. Caveat: tag replication is async/separate from object replication, so a replicated staging object may briefly exist without tags (harmless for indexing, which reads the body not tags). Related: [[feedback-es-term-empty-string]].
