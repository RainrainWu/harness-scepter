---
name: pin-registry-modules-exactly
description: Pin public Terraform registry modules to an exact version, never a `~>` range, and delete module inputs that the module's source shows are inert
metadata:
  type: feedback
  repo: chat-retrieval
---

Pin public registry modules to an exact version — `version = "2.9.0"`, not `version = "~> 2.0"`.

**Why:** no Terraform lock file is committed in `chat-retrieval`, so every CI `init`
re-resolves the constraint and a module minor can change the IAM and association
resources it generates with a zero-line diff in the repo. Every registry-module call site
pins exactly (`terraform/agents-agentcore/otel_collector.tf` → `10.5.0`,
`terraform/langfuse/eks_pod_identity.tf` → `2.9.0`, checked 2026-10-12); a `~>` range was
flagged in review as the only floating pin in the repo.

**How to apply:** resolve what the range currently gives (registry API
`registry.terraform.io/v1/modules/<ns>/<name>/<provider>` → `version`) and pin that.

Same review round: **read the module's source before passing an input.** `policy_name_prefix`
on `terraform-aws-modules/eks-pod-identity` looks like it names the custom policy but is
read only by the module's canned-policy files — `aws_iam_policy.custom` takes
`name = var.use_name_prefix ? null : var.name`. An inert input survives in the diff as a
naming decision that was never applied, which is worse than not setting it. Confirming a
variable *exists* is not confirming it is *used* on your code path.

Related: [[inherit-paved-road-module-defaults]], [[chat-retrieval-s3-trivy-baseline]].
