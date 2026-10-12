---
name: owner-tag-is-live-abac-key
description: The AWS `Owner` tag is a live ABAC authorization key wired through 9fin/aws-sso — retagging it moves real human access in prod, so retag PRs must be exact-scope.
metadata:
  type: reference
---

`9fin/aws-sso` builds a per-team IAM policy for every `ddep-team-*` that conditions on `aws:ResourceTag/Owner`, covering ~50 actions (`s3:GetObject/PutObject`, `sqs:ReceiveMessage/PurgeQueue`, `ecs:UpdateService`, `ssm:GetParameter*`, `kms:Decrypt`, …). `aws_s3_bucket_abac` is enabled on the search-infra-connector ingestion buckets. Staging has no team permission sets, so only prod access actually moves.

**Why:** an `Owner` retag looks cosmetic in the diff but is an access-control change on apply. Bundling anything else into that diff (a tag-semantics refactor, a collapsed tag block, an opportunistic rename) makes the access delta unreviewable.

**How to apply:** treat `Owner` retag tickets as exact-scope — change only the enumerated sites, never hoist or collapse neighbouring tag keys in the same PR. When a per-resource `tags` block carries both `Application` and `Owner`, delete only the `Owner` line: `Application` there usually differs from the `default_tags` value and dropping the block would silently retag prod resources. Related: [[sic-tfvars-doubles-as-python-config]].
