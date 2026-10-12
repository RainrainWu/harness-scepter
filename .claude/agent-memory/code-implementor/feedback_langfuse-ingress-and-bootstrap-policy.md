---
name: langfuse-ingress-and-bootstrap-policy
description: For the chat-retrieval langfuse data stores, state network reachability as configuration rather than as a policy ruling — Rain reversed a blanket "no direct human access" reading on PR #1430
metadata:
  type: feedback
  repo: chat-retrieval
---

Rain reversed an earlier round that had removed Netskope ingress and framed the result as a
policy. The lasting instruction is about *framing*: describe what this root grants ("this root
grants no Pritunl ingress"), never write "not allowed" and cite a PR review — that is exactly
what got reversed.

- **Netskope Publisher ingress stays.** `tfm-aws-rds-postgres` declares
  `aws_vpc_security_group_ingress_rule.netskope` with no `count`/`for_each`, so 5432 is
  unconditional and not switchable off from a caller root; denying the same on 6379 bought
  posture, not isolation, so the locally-owned ElastiCache SG grants it too.
- **Pritunl is not carried over**, and never re-introduce the hardcoded
  `var.environment == "prod" ? "sg-…" : "sg-…"` conditional copied from `terraform/chat/redis.tf`.
- **The one-time Postgres bootstrap runs from an in-cluster pod by preference** — a short-lived
  `kubectl run --image=postgres:17-alpine` with `PSQL_HISTORY=/dev/null` and the password typed at
  the `psql -W` prompt — because it needs no VPN client or proxy. A preference, not the only route.

**How to apply:** under the AWS VPC CNI a plain `kubectl run` pod uses the node ENI and so carries
the node/cluster SG; chat-retrieval has no `SecurityGroupPolicy`, so an `*_eks_security_group_id`
tfvar feeding `service_access` means the node SG and should say so. When a README claims
reachability, re-derive it from the SGs that exist — two review rounds on #1430 went on prose that
had drifted from the Terraform.

Related: [[langfuse-cache-naming-tiers]].
