## Cross-repo

- [CODEOWNERS team-only convention](reference_codeowners-team-only-convention.md) — all 9fin repos use @team entries only; individual-login owners can self-lock PRs given org's require_code_owner_review ruleset.
- [Verify PR diff size, not title](feedback_verify-pr-diff-size-not-title.md) — post-merge legitimacy checks: don't trust "trivial bump" framing, confirm the real diff via `gh pr view --json files`.

## search-infra-connector

- [inspection guide](reference_search-infra-connector-inspection-guide.md) — load whenever reviewing this repo: what you can't run (`make test`/`test-integration` need AWS/VPC), what `pre-commit --all-files` auto-fixes behind your back, the silent-write and signature-drift trap families, ruff/pyrefly blind spots, tenant/partition invariants, and the settled DOCS-1156 inference design.
- [SigNoz provider cred injection is org-wide](reference_signoz-terraform-provider-cred-injection.md) — gha-terraform already injects SIGNOZ_ACCESS_TOKEN/ENDPOINT into every plan/apply step; explicit `var.signoz_access_token` wiring defeats it and traps on-pr.yml plan jobs missing tf_vars (DOCS-1135).
- [SigNoz dashboard JSON custom_colors brace bug](reference_signoz-dashboard-json-custom-colors-brace-bug.md) — composite legend keys need `{attr="val"}<suffix>`, not `{attr="val" <suffix>}`; wrong form is a silent dead key, no tool catches it (DOCS-1135 R6).
- [SigNoz SQS panel array-order legend pattern](reference_signoz-sqs-panel-array-order-legend.md) — 3 SQS panels order legend by builder_query array position (per the file's own design doc), not query-name letter; adding a tier = front/back-insert block + custom_colors; panel descriptions hardcode queue count/letter-range and go stale each time (DOCS-1185 R2).
- [xdist_group markers are inert](reference_xdist-group-markers-are-inert.md) — nothing passes `-n`/`--dist`; the markers document intent and are NOT active serialization, despite claims otherwise.
- [ingest_source multi-doc batching](reference_ingest-source-multi-doc-batching.md) — one SQS message can carry multiple document_uuids; per-doc loops must not raise mid-loop or later docs starve every redrive.

## Cross-repo (techniques)

- [verify provider JSON schema without terraform CLI](reference_verify-terraform-provider-json-schema-without-cli.md) — fetch the provider's own GitHub docs/resources/*.md + tests/testdata fixtures to sanity-check jsondecode()-sourced attributes when init/plan isn't runnable.
