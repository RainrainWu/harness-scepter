---
name: owner-tag-is-live-abac
description: The Owner tag is the org's live ABAC key for human SSO access via 9fin/aws-sso, so retagging Owner moves console/CLI access between teams at apply time - in the production account only.
metadata:
  type: reference
---

**`Owner` is not a cosmetic tag.** `9fin/aws-sso` → `terraform-modules/iam-team-policy/iam-per-tag.tf`
builds, for **every** team, a `PerTagTeamPolicy` statement allowing ~50 actions (s3 Get/Put/ListBucket,
sqs message ops, `ecs:UpdateService`, `ssm:GetParameter*`, `secretsmanager:Get*`, `kms:Decrypt`,
`states:StartExecution`, `cloudwatch:PutMetricAlarm …`) on `resources = ["*"]`, conditioned on
`aws:ResourceTag/Owner == <team_name>`. `merge-policies.tf` folds it into every team's permission set.
So **changing a resource's `Owner` value moves human console/CLI access from the old team to the new
one, instantly, at apply time.**

**Where it is actually provisioned** (verified live 2026-09-16):

- **production: YES.** Per-team `AWSReservedSSO_ddep-team-*` roles exist, each carrying
  `PerTagTeamPolicy` with its own team name.
- **staging: NO.** Only generic permission sets (`power-access`, `read-only`, `AWSAdministratorAccess`,
  …), whose conditions use `aws:PrincipalAccount`, not `ResourceTag`. A retag in staging changes no
  human access.

**How to apply:** treat any `Owner` tag change as a permission change. Diff the two teams' memberships
in `9fin/repos` `terraform/gh-teams/__locals.tf` and name who loses access — whoever is only in the
*old* team. Grepping the service repo for `aws:ResourceTag` finds nothing and is misleading; the
condition lives in `aws-sso`, which service repos never reference. S3 is only in scope where the
bucket has `aws_s3_bucket_abac` enabled.

Related: [[sic-terraform-tag-topology]], [[github-deploy-role-iam-deny]] (the deploy role is
AdministratorAccess with no tag conditions, so it can always perform the retag itself).
