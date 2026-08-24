## Cross-repo

- [CODEOWNERS team-only convention](reference_codeowners-team-only-convention.md) — all 9fin repos use @team entries only; an individual-login owner can self-lock their own PRs under the org's code-owner-review ruleset.
- [Verify PR diff size, not title](feedback_verify-pr-diff-size-not-title.md) — a brief calling a merge "a trivial bump" can be wrong; confirm via `git diff --stat` and `gh pr view --json files`.
- [Verify each clause of multi-part review comments](reference_verify-each-clause-of-multipart-review-comments.md) — read the real thread; a diff can satisfy half of "do A and B" and still look addressed.
- [Verify provider JSON schema without the terraform CLI](reference_verify-terraform-provider-json-schema-without-cli.md) — pre-commit gives no schema signal for `jsondecode()` blobs; use the provider's generated docs + test fixtures.

## search-infra-connector

- [Inspection guide](reference_search-infra-connector-inspection-guide.md) — load whenever reviewing this repo: what you can't run locally, what pre-commit auto-fixes behind your back, the silent-write and signature-drift trap families, lint/type-checker blind spots, tenant and partition invariants, the inference design plus its two live defects and the visibility-timeout gap on three of four queues.
- [PermanentIngestionError deletes, never redrives](reference_search-infra-connector-permanent-error-classification.md) — S3-tagging ClientErrors are uniformly Permanent, so a transient failure is swallowed; flag when a new tag's ticket also rules out backfill.
- [`ingest_source` multi-doc batching](reference_ingest-source-multi-doc-batching.md) — one SQS message can carry several document_uuids; a raise inside a per-doc loop starves every doc behind it on every redrive.
- [xdist_group markers are inert](reference_xdist-group-markers-are-inert.md) — nothing passes `-n`/`--dist`; they document intent, not active serialization, despite claims otherwise.
- [SigNoz dashboard JSON traps](reference_signoz-dashboard-json-traps.md) — `custom_colors` composite keys need the brace before any suffix, and the SQS panels order series by array position; no tool catches either.
- [SigNoz provider creds are injected org-wide](reference_signoz-terraform-provider-cred-injection.md) — `gha-terraform` already sets the env vars; explicit `var.signoz_access_token` wiring defeats that and traps plan-only jobs.
