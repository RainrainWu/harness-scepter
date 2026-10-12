---
name: chat-retrieval-rds-aws-managed-kms-exception
description: The four prod chat-retrieval RDS instances are hardcoded into tfm-aws-rds-postgres's prod-only aws_managed_key_exception allowlist, so they stay on the AWS-managed KMS key — known debt tracked by PLA-48, not a finding. Staging is not allowlisted, and renaming a prod DB silently drops it off.
metadata:
  type: reference
  repo: chat-retrieval
---

`__locals.tf` in `9fin/tfm-aws-rds-postgres` (tag `v1`, checked 2026-10-12) lists
`chat-db`, `chat-replica-db`, `arize-phoenix-db`, `arize-phoenix-replica-db` (plus
`financials-service-db`, `questions-api-service-db`) in **`aws_managed_key_dbs_prod` only**;
`aws_managed_key_dbs_staging` holds just the latter two. So chat-retrieval's **staging** DBs get a
module CMK; only prod is the exception.

`kms_key_id = var.kms_key_id != null || local.aws_managed_key_exception || var.replicate_source_db != null ? var.kms_key_id : aws_kms_key.rds[0].arn`
— an allowlisted instance with no explicit key resolves to `null` and stays on the AWS-managed key.
A **replica** also gets `null` regardless of the allowlist, inheriting its source's key as AWS
requires.

**How to apply:** don't raise "this prod DB isn't using a CMK" on these four — deliberate, documented
debt from an import (https://linear.app/9fin/issue/PLA-48). Do flag a rename: matching is on
`local.identifier` (`"${service_name}-db"` unless `identifier_override`), so renaming a prod primary
silently drops it off the allowlist and the next apply creates a CMK and attempts to re-encrypt.

Related: [[rds-storage-alarm-coupling]], [[tfm-aws-rds-postgres-parameter-group-facts]].
