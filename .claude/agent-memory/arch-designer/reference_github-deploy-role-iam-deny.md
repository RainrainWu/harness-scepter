---
name: github-deploy-role-iam-deny
description: The github-deploy CI role in every 9fin AWS account is AdministratorAccess minus an inline deny on iam:CreateUser and iam:CreateAccessKey, so any design needing a static IAM access key can never be Terraform-managed from repo CI.
metadata:
  type: reference
---

`9fin/gha-terraform`'s reusable `terraform.yml` assumes `role/github-deploy` by default. That role
carries `AdministratorAccess` **plus an inline deny** named `github-deny-iam`:

- **Denied:** `iam:CreateUser`, `iam:CreateAccessKey`, `iam:CreateLoginProfile`, `iam:CreateGroup`,
  `iam:AddUserToGroup`, `iam:AttachUserPolicy`, the MFA-device actions, most `organizations:*`,
  `account:{Disable,Enable}Region`, and any action on the deny policy itself.
- **Not denied:** `iam:CreateRole`, `iam:PutRolePolicy`, `iam:AttachRolePolicy`, `iam:CreatePolicy`,
  and all `eks:*`.

**Architectural consequence:** any design reaching for an IAM **user** with a static access-key pair
is un-IaC-able — Terraform in CI cannot create it, so it becomes a hand-made, hand-rotated credential
outside every repo's state. Push designs toward IAM **roles** (Pod Identity, task roles, assumed
roles). Consistent with there being zero `aws_iam_user` / `aws_iam_access_key` resources anywhere in
the workspace. Verify with
`aws iam get-role-policy --role-name github-deploy --policy-name github-deny-iam`.

Related: [[eks-staging-pod-identity-standard]]
