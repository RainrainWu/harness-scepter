---
name: sic-tflint-rules-live-in-gha-terraform
description: search-infra-connector has no repo-local .tflint.hcl — the tag rule that gates CI lives in 9fin/gha-terraform, so local `make pre-commit` never checks tags; here is how to reconstruct the CI run.
metadata:
  type: reference
  repo: search-infra-connector
---

Local `make pre-commit` proves little about Terraform tags in this repo: there is no repo-local `.tflint.hcl`, so `terraform_tflint` runs default rules only, and `terraform_trivy` is path-scoped to `document_ingestion_(infra|scheme)` and `es_otel_collector` — it never sees the top-level root or `ecr/`.

The gate that actually fails CI is `aws_provider_missing_default_tags`, configured in `9fin/gha-terraform`'s `.tflint.hcl` and injected only by the workflow. Required key set is exactly `Application, Environment, Owner, Managed-By, Product-Area, Git-Repo`.

**How to apply:** fetch that `.tflint.hcl`, strip its `plugin_dir` line, install the pinned `aws@0.48.0` + `terraform@0.15.0` plugins into a scratchpad dir, then run per root with `TFLINT_PLUGIN_DIR=<dir> tflint --chdir <root> --config <cfg>`. `--chdir` avoids any `cd`. Drop the `signature = "pgp"` line if PGP verification isn't available locally. Always run a negative control (delete one required tag in a scratchpad copy of a root and confirm the rule fires) — a misconfigured reconstruction exits 0 silently and looks like a pass. The four `default_tags`-carrying roots are `terraform/`, `terraform/ecr/`, `terraform/es_otel_collector/`, `terraform/document_ingestion_infra/`.

Related: [[owner-tag-is-live-abac-key]], [[sic-precommit-needs-uv-sync]].
