---
name: 9fin-ssm-parameter-kms-role-gate
description: Adding a SecureString to a 9fin aws-ssm-parameters group is two changes, not one — the parameter shell and the group CMK's key_service_roles allowlist; a consumer role that matches no prefix gets a KMS AccessDenied that reads like an SSM permissions problem.
metadata:
  type: reference
  repo: chat-retrieval
---

`9fin/aws-ssm-parameters` groups are created by `tfm-aws-ssm-parameters?ref=v2`, which builds
**one CMK per `parameter_group`** and gates decrypt on a `key_service_roles` ARN list. A new
SecureString therefore needs *two* edits, and reviewers usually notice only the first:

1. the parameter **shell** in `local.<group>_parameters` (name + `type` + `description` only —
   the repo never stores values; the module sets `ignore_changes = [value]` and values are
   written out of band with `aws ssm put-parameter --overwrite`);
2. the consumer's role in `key_service_roles`, or every `GetParameter --with-decryption` fails
   with a KMS `AccessDenied`.

**Grants are per group and differ, so check the specific group's list.** In
`terraform/ssm-classic/`: `service-chat-retrieval.tf`'s group grants `chat-retrieval*`,
`retrieval*`, `chat*`, `arize-phoenix*`, `agents*` — **not** `eks-external-secrets`, so an
EKS-hosted consumer of a `/chat-retrieval/*` parameter needs an explicit addition. The
`langfuse` group in `service-ai-evaluations.tf` *does* grant `eks-external-secrets` and
`github-deploy`, because External Secrets syncs it into the cluster. API keys and `nf-mcp` are
deliberately separate modules with different roles, so copying a parameter into the wrong group
silently changes who can read it.

**Org convention for OIDC pairs, verified 2026-09-25 across all of `ssm-classic/`:** every
`*/OIDC_CLIENT_ID` is a plain `String` and every `*/OIDC_CLIENT_SECRET` is a `SecureString`.
Don't flag a `String` client ID as a missed encryption.

Related: [[chat-retrieval-rds-aws-managed-kms-exception]].
