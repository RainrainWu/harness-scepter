---
name: eks-pod-identity-policy-name-prefix-inert
description: In terraform-aws-modules/eks-pod-identity v2.x, policy_name_prefix only names the canned policies; a custom policy is always named from var.name, so passing policy_name_prefix alongside attach_custom_policy is accepted but inert.
metadata:
  type: reference
  repo: chat-retrieval
---

`terraform-aws-modules/eks-pod-identity/aws` v2.x (checked at v2.9.0):

- `aws_iam_policy.custom` in `main.tf` takes `name = var.use_name_prefix ? null : var.name` — it never reads `var.policy_name_prefix`. That variable is only interpolated by the canned policy files (`external_dns.tf`, `velero.tf`, `aws_ebs_csi.tf`, …) as `coalesce(var.<x>_policy_name, "${var.policy_name_prefix}<X>")`.
- So `policy_name_prefix = "Foo_"` next to `attach_custom_policy = true` passes validate and plan but has **no effect**: role and custom policy both end up named `var.name`. It reads as a naming decision that isn't one.
- The role-ARN output is `iam_role_arn` (`try(aws_iam_role.this[0].arn, null)`). There is no `role_arn`.
- `~> 2.0` floats to the newest 2.x, and 2.9.0 raises the floor to AWS provider `>= 6.28`. With no committed `.terraform.lock.hcl` (chat-retrieval commits none), each init can resolve a different module minor.

**Why this matters:** the inertness is invisible — nothing lints it, and the plan output shows the real name only if you read the policy resource. Verify module input *usage*, not just input *existence*, before crediting a config line.

Related: [[chat-retrieval-qa-harness-limits]], [[langfuse-helm-values-verification]]
