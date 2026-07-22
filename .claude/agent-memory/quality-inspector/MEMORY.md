## Cross-repo

- [CODEOWNERS team-only convention](reference_codeowners-team-only-convention.md) — all 9fin repos use @team entries only; individual-login owners can self-lock PRs given org's require_code_owner_review ruleset.

## search-infra-connector

- [inspection guide](reference_search-infra-connector-inspection-guide.md) — load whenever reviewing this repo: `make pre-commit` scope, `make test` needs AWS creds, port/adapter defaults not caught by mypy, TypeAgnosticDocumentFlat silent-drop trap, zero test coverage on `S3GatewayV2`, tenant-subclass-not-field pattern (DOCS-1059).
