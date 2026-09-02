---
name: chat-retrieval-rds-aws-managed-kms-exception
description: All four chat-retrieval RDS instances are hardcoded into tfm-aws-rds-postgres's aws_managed_key_exception list, so they keep the AWS-managed KMS key and the module creates no CMK for them - a known debt tracked by PLA-48, not a misconfiguration to flag.
metadata:
  type: reference
  repo: chat-retrieval
---

`__locals.tf` in `9fin/tfm-aws-rds-postgres` carries `aws_managed_key_dbs_prod` /
`aws_managed_key_dbs_staging` allowlists, identical in both envs, and **all four chat-retrieval
databases are on them**: `chat-db`, `chat-replica-db`, `arize-phoenix-db`,
`arize-phoenix-replica-db` (alongside `financials-service-db`, `questions-api-service-db`).

For a listed identifier, `kms_key_id = var.kms_key_id != null || local.aws_managed_key_exception ?
var.kms_key_id : aws_kms_key.rds[0].arn` — so with no explicit key the module resolves to `null` and
creates **no** `aws_kms_key.rds`, leaving the instance on the AWS-managed key.

**How to apply:** don't raise "this DB isn't using a CMK" as a finding on these four — it is
deliberate, documented debt from an import, tracked at
https://linear.app/9fin/issue/PLA-48. The matching is on `local.identifier`
(`"${service_name}-db"` unless `identifier_override`), so **renaming a service or changing its
identifier silently drops it off the allowlist** and the next apply would create a CMK and attempt
to re-encrypt. That is the change worth flagging. Verified at `v1` = `4d01876`, 2026-08-31.

Related: [[rds-storage-alarm-coupling]], [[tfm-aws-rds-postgres-parameter-group-facts]].
