---
name: github-deploy-oidc-trust-not-environment-scoped
description: The prod github-deploy role (120164740782) trusts OIDC subs with no GitHub environment, so `environment: prod` is approval-only; evidence and where envs are defined
metadata:
  type: reference
---

The `github-deploy` role in the production account (120164740782) does not require the
`environment:prod` OIDC `sub`. Jobs with no `environment:` assume it successfully. As of
2026-10-12 the evidence was:
- `9fin/document-extraction` `on_pr.yml` "render plan doc_layout_v2 (prod)", which runs on a
  `pull_request` sub (run 37626369728, AWS step succeeded)
- `9fin/document-extraction` `v2-deploy-production.yml` `copy-models` / `run-post-deployment-tests`
- `9fin/repos` `provision.yml`

The trust policy itself isn't in any repo in this workspace. Live runs are the only proof.

GitHub environments come from `repos/terraform/repos/modules/github-repo/main.tf`, which
defines a fixed set. `prod` and `prod-workloads` always have team reviewers.
`staging`, `staging-workloads` and `dev-workloads` get reviewers only behind the
`manual_review_*` flags. All of them set `can_admins_bypass = true`. You can't give one
job an exemption from an environment's required reviewers. The only options are to drop
the environment or point the job at a different environment.

**How to apply:** in SIC and its siblings, an `environment: prod` block on a job that reads
no `secrets.*`/`vars.*` does nothing except add an approval gate. Dropping it is safe for
OIDC. A new unprotected environment would be a change in the `repos` module, not in the
consuming repo. See [[github-deploy-role-iam-deny]].
