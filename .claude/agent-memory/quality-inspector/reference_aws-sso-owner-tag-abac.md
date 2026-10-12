---
name: aws-sso-owner-tag-abac
description: The Owner tag is live IAM authorization in 9fin/aws-sso — a per-team ABAC policy over ~55 actions keyed on aws:ResourceTag/Owner, with the team list discovered dynamically from Identity Center groups, so an Owner value matching no group silently grants nobody.
metadata:
  type: reference
---

# `Owner` is a live authorization key, not a cost-allocation label

In `9fin/aws-sso`, `terraform-modules/iam-team-policy/iam-per-tag.tf` emits one statement per
team: `Allow` on `local.final_actions` for `resources = ["*"]`, conditioned
`StringEquals aws:ResourceTag/Owner == var.team_name`.

`local.base_actions` is ~55 actions spanning s3 Get/Put/ListBucket, sqs
send/receive/delete/purge, lambda invoke, ecs UpdateService, dynamodb reads, secretsmanager
Get\*, ssm GetParameter\*, kms Encrypt/Decrypt/GenerateDataKey, states Start/Stop/Redrive, rds
snapshot + log download, cloudwatch PutMetricAlarm. `var.additional_actions` appends per-team
extras.

Three facts that decide whether a proposed `Owner` value actually works:

1. **The team set is discovered, not declared.** `terraform/__locals.tf` builds `teams` from
   `data.aws_identitystore_groups` filtered on a `ddep-` prefix. The policy exists iff an
   **Identity Center group** of exactly that name exists. A GitHub team of the same slug is a
   *different* system and proves nothing. Before signing off a re-tag, confirm the Identity
   Center group — that is the one link no repo file can settle.
2. `terraform/policy-documents/iam-inline-merged.tf` holds `local.team_specific_policies`, keyed
   by the same names. A team appearing there is strong (not conclusive) evidence the group is
   live.
3. **`StringEquals`, so the match is exact.** Changing an `Owner` value is an atomic transfer:
   the old team loses all ~55 actions at apply time and the new team gains them. No overlap
   window, no partial state.

Corollary for S3: `aws_s3_bucket_abac` makes the *bucket's* `Owner` tag the ABAC input, so a
bucket re-tag flips object access too without touching object tags.

Related: [[gha-terraform-tflint-required-tags]], [[codeowners-team-only-convention]].
