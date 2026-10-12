---
name: tfm-rds-postgres-traps
description: tfm-aws-rds-postgres traps that bite callers pinned to the floating v1 tag - allocated_storage now really resizes replicas, the 400 GiB gp3 IOPS cliff, service_access superseding allowed_security_group_ids, Pritunl ingress gone, and the resources the module creates unasked.
metadata:
  type: reference
  repo: chat-retrieval
---

Every `chat-retrieval` caller pins `?ref=v1`, a **floating** annotated tag (see
[[tfm-moving-major-tag]]), so this module's behaviour changes with no diff in our repo.
Re-read the module before reusing any older review. Last checked 2026-10-12: `v1` → v1.10.6; every
claim below still held.

**`allocated_storage` is passed unconditionally, including to replicas.** It drives three
things at once — the real disk, `free_storage_threshold` (= `allocated_storage × 1 GiB × 0.15`),
and `iops_baseline_gp3` (`allocated_storage < 400 ? null : 12000`). An earlier version nulled it
on replicas, so a repo that passes the primary's size to a replica *as a harmless no-op* now
genuinely resizes that replica on its next apply. `terraform/chat/rds.tf` and
`terraform/evaluation/rds.tf` both do this; evaluation is pinned at exactly `400`, the boundary
where RDS restripes onto 4 volumes (hours in `Modifying`, and `apply_immediately` defaults to
**true**). Read the plan on those roots rather than assuming a no-op. A replica's disk is
independent of its source in RDS, so a replica that should differ needs its own variable.

**Treat 400 GiB as a cost cliff, not a number** — crossing it silently provisions 12 000 IOPS.
`storage_type` defaults to gp3.

**`allowed_security_group_ids` is deprecated in favour of `service_access`**
(`map(object({ sg_id, port=5432, description, owner_repo }))` — same ingress, plus
`Application`/`Git-Repo`/`Managed-By` tags). `terraform/langfuse` uses the new input;
`terraform/chat` and `terraform/evaluation` are still on the deprecated one.

**The Pritunl VPN ingress rule was removed.** Only Netskope, declared `service_access` /
`allowed_security_group_ids`, and the optional proxy are granted — don't assume
laptop-over-VPN `psql` reaches a new DB.

**Things it does unasked:** creates its own KMS CMK (unless `kms_key_id` is set or the identifier
is in the hard-coded `aws_managed_key_dbs_*` grandfather list — prod `chat-db`, `chat-replica-db`,
`arize-phoenix-db`, `arize-phoenix-replica-db`, plus two non-chat DBs);
creates SNS topic `${service_name}-db-alerting` plus the SOC2 alarm set; tags non-prod
`CrossAccountBackupCopy = "Weekly"`, which its own comment admits current backup policies don't
support. `db_subnet_group_name` defaults to the account-wide `db-isolated-subnets`, but both
chat/evaluation build their own group instead.

**Master password, two exclusive paths.** `admin_password_manage = true` (default) → RDS manages
it in Secrets Manager, read via `master_user_secret_arn` (JSON). `false` → the module generates a
`random_password` and writes a **plain-string** secret `${service_name}/rds/master`. All
chat-retrieval callers use `false`. Only `environment`, `service_name` and `allocated_storage`
have no default; the last is required even on replicas because it feeds the alarm.

`storage_throughput` remains unexposed — adding it is a coordinated release across the ~18
consuming repos, not a local edit. `backup_retention_period` is forced to `0` on replicas.

Related: [[eks-staging-node-sg-datastore-ingress]], [[chat-retrieval-secret-handling]]
