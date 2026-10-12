---
name: tfm-aws-rds-postgres-ingress-model
description: The six ingress rule sets on tfm-aws-rds-postgres@v1's managed SG — netskope on 5432 is UNCONDITIONAL, so any doc claiming "5432 is reachable only from service_access" or "no human access to the DB" is false.
metadata:
  type: reference
  repo: chat-retrieval
---

`security_group.tf` in `9fin/tfm-aws-rds-postgres` puts **six** ingress rule sets on the
module-managed `aws_security_group.rds` (re-checked on `v1`, 2026-10-12):

- `apps` — `for_each = toset(var.allowed_security_group_ids)` on 5432 (DEPRECATED in favour of
  `service_access`).
- `service` — `for_each = var.service_access`, port from `each.value.port`, which is
  `optional(number, 5432)`. A caller's `service_access` object may legitimately **omit** `port`;
  a missing `port` key is not a defect.
- `db_runners` and `staging_refresh_eks` — each `count`-gated on a module-resolved SG id (the
  db-bootstrap GitHub runners; EKS nodes for the staging DB refresh), both on 5432.
- `netskope` — **no `count`, no `for_each`**: unconditional 5432 ingress from
  `data.aws_security_group.netskope` (`name = "netskope-publisher"`). Every instance built from
  this module is reachable from the Netskope Publisher SG from the first apply.
- `proxy` — `count = var.proxy.enabled ? 1 : 0`, self-referential on 5432.

**Why this matters for review:** a README saying the DB has "no ingress until
`<x>_eks_security_group_id` is set", "5432 is reachable only from `service_access`", or "no direct
human access" is **wrong**, and wrong in the security-posture direction an auditor reads. It also
makes any "the one-time bootstrap cannot run until the workload SG lands" claim a false blocker —
the Netskope path is always there. The egress rule is `0.0.0.0/0` `-1` with
`#trivy:ignore:AVD-AWS-0104`.

**Contrast with a locally-owned ElastiCache/Redis SG in the same root:** there the caller writes
every rule itself, so "empty `for_each` means zero ingress" genuinely does hold. Don't let the two
SGs' models bleed into one sentence.

Related: [[tfm-aws-rds-postgres-parameter-group-facts]], [[rds-storage-alarm-coupling]].
