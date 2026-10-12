---
name: langfuse-cache-naming-tiers
description: Naming in chat-retrieval terraform/langfuse is decided per tier — AWS infra elasticache_*, engine-specific valkey, protocol and cross-repo contract redis — so never blanket search-replace one for another
metadata:
  type: feedback
  repo: chat-retrieval
---

A reviewer on PR #1430 asked for `redis.tf` → `aws_elasticache.tf`; Rain then closed the seam it
left (an `elasticache_*` output whose value was `aws_security_group.redis.id`). The rule that came
out of it is that the name follows *what the thing is*:

- **AWS infra** → `elasticache_*` (file, SG, subnet group, variables, outputs).
- **Engine** → `valkey` (`engine`, `family = "valkey8"`, replication-group and parameter-group
  names).
- **Protocol / cross-repo contract** → `redis` (the `/langfuse/redis-auth-token` SSM path owned by
  `9fin/aws-ssm-parameters`, and `rediss://` URLs — Valkey speaks RESP, so the client scheme
  really is `rediss://`).

**How to apply:** a blanket rename breaks the SSM contract and makes the engine names wrong. Don't
propagate the scheme to `terraform/chat/` or `terraform/retrieval/`, whose `redis.tf` predates it.
Before renaming any AWS resource, check `name` isn't ForceNew (it is on `aws_security_group` and
`aws_elasticache_subnet_group`) — free only while the resource is still absent from state.

Related: [[langfuse-ingress-and-bootstrap-policy]].
