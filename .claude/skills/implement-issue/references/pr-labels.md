# PR labels

Repo-scoped label rules for PRs opened or refined by this skill. Currently only `search-infra-connector` is in scope — every other repo skips label application entirely.

## Scope

- **In scope:** `search-infra-connector`
- **Out of scope:** every other repo — do not query labels, do not apply labels, do not mention labels in the confirmation

## Whitelist

Only these three labels may be applied by this skill, regardless of what else exists in the repo:

- `aws` — AWS/infra touches (IAM, ECS task defs, SQS, S3, CloudWatch, VPC, SSM, Secrets Manager, Terraform under this repo)
- `elasticsearch` — Elasticsearch touches (index templates/mappings, ILM, queries, ingest pipelines, ES client code, connector logic)
- `devex` — developer experience (CI, Makefile, pre-commit, tooling scripts, lint/format config, dev docs)

Pick zero, one, two, or all three based on what the ticket + diff actually touch. A PR can be legitimately unlabeled if none apply — do not force-fit.

## Procedure

1. **Guard by repo.** If `<repo>` is not `search-infra-connector`, skip this reference entirely.
2. **List available labels** (confirm the whitelist entries actually exist in the repo):
   ```
   gh api repos/9fin/search-infra-connector/labels --jq '.[].name'
   ```
3. **List current PR labels** (refinement only — new PRs have none):
   ```
   gh pr view <number> --repo 9fin/search-infra-connector --json labels -q '.labels[].name'
   ```
4. **Decide.** From `aws` / `elasticsearch` / `devex`, keep only labels that (a) match the change per the rules above, (b) exist in the repo per step 2, and (c) are not already on the PR per step 3.
5. **Apply** (skip if the resulting list is empty):
   ```
   gh pr edit <number> --repo 9fin/search-infra-connector --add-label <label>[,<label>...]
   ```
6. **Report** the applied labels in the final confirmation. If none applied, say so.
