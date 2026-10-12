---
name: eks-staging-node-sg-datastore-ingress
description: eks-staging pod traffic to RDS/ElastiCache carries the node security group, NOT vpc_config cluster_security_group_id, so a rule written against the cluster SG applies cleanly and still drops every packet; and the node SG is Karpenter-shared with CI runners.
metadata:
  type: reference
---

**Grant the `eks-staging-node` security group, never `cluster_security_group_id`.** The
EKS-managed cluster SG is normally attached to managed-node-group ENIs, but here the node group's
launch template sets its own `SecurityGroupIds`, which suppresses that default. Running instances
carry only the node SG, so an ingress rule referencing `vpc_config[0].cluster_security_group_id`
(or the `cluster_security_group` module output) **applies without error and still drops pod
traffic** — the classic silent failure on this kind of ticket. Re-verify with
`aws ec2 describe-instances --filters Name=instance.group-id,Values=<node-sg>`.

The VPC CNI has `ENABLE_POD_ENI=true` / `POD_SECURITY_GROUP_ENFORCING_MODE=standard`, but there
are **zero branch ENIs** in the VPC — security-groups-for-pods is enabled and unused, so pods take
node-ENI secondary IPs and the node SG. Treat "attach a dedicated pod SG via SecurityGroupPolicy"
as unproven here; `infra-tf` ships a dormant precedent (`aws_security_group.github_runners_db`)
referenced by nothing. Watch: as of 2026-10-12 `infra-tf` adds a `cilium` pod-identity role with ENI
permissions while the `vpc-cni` addon is still configured — if Cilium takes over pod networking,
re-verify which SG pod traffic carries.

**Caveat that belongs in every review:** the node SG is tagged `karpenter.sh/discovery`, so
Karpenter capacity gets it too — including the `github-amd64` self-hosted GitHub Actions runners.
Granting the node SG grants every CI runner pod in staging, not just the intended service. This was
accepted deliberately for Langfuse (AIH-387, applied); say so out loud on any repeat.

**House pattern for the grant** — a literal `sg-` id in tfvars, not a data source, fed into a
`service_access` map of the `tfm-aws-rds-postgres` object shape (`sg_id` / `port` / `description` /
`owner_repo`). Live examples: `chat-retrieval/terraform/langfuse/env/staging/.../config.tfvars`
(`langfuse_eks_security_group_id`) and `9fin-db-migrations/terraform/rds/env/staging/...`. `infra-tf`
publishes no remote-state output for the node SG, so a data lookup would have to key off another
team's tags.

Related: [[eks-staging-pod-identity-standard]], [[tfm-rds-postgres-traps]]
