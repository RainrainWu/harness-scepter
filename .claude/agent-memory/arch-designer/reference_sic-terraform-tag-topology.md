---
name: sic-terraform-tag-topology
description: search-infra-connector has six terraform root-ish dirs (not the two its CLAUDE.md claims), four tag surfaces, and an ecr/ root that a deploy workflow triggers on but no job ever applies.
metadata:
  type: reference
  repo: search-infra-connector
---

The local (untracked) `terraform/CLAUDE.md` says "two independently-deployed Terraform roots". That is **stale** — there
are six root-ish dirs (`terraform/`, `document_ingestion_infra/`, `es_otel_collector/`, `ecr/`,
`signoz/`, `document_ingestion_scheme/`), and they differ in ways that matter for any repo-wide change.

- **`ecr/` is applied by hand and nothing catches drift.** `terraform/ecr/**` appears as a *path
  trigger* on `document-ingestion-infra-deploy-prod.yml`, but **no job sets `tf_dir: terraform/ecr`** —
  so a change there starts a workflow that never applies it, which looks more covered than "no CI at
  all". Its state also lives in a *third* account (core-platform-prod), not staging/prod.
- **The 7 per-resource `tags` overrides in the top-level root are not pure duplication.** Each sets
  `Application = local.app_name_elasticsearch_ingestion`, which genuinely differs from the
  `default_tags` value `local.app_name`. Only the `Owner` line in each is redundant — deleting a whole
  block silently rewrites that resource's `Application` tag.
- **tflint only flags the roots with a literal map.** `aws_provider_missing_default_tags` does not
  resolve `default_tags { tags = local.tags }`, so `document_ingestion_infra` and `es_otel_collector`
  can be non-compliant while passing lint. Fix tags by RFC, not by what turns CI green.
- **`document_ingestion_scheme/` has no provider** (`__providers.tf` is empty) and defines a
  `local.tags` that is never referenced — dead code, not a tag surface.
- **SAM `template.yaml` is a fourth tag surface**, deployed by `make ci-deploy-{staging,prod}`, not by
  Terraform, with its own `Owner` tag and a stale `Git-Repo: gitlab.com/...`.

Related: [[owner-tag-is-live-abac]], [[gha-terraform-tflint-annotation-cliff]].
