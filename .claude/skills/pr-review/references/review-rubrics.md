# PR Review — Step 0 & Severity Rules

## Step 0 — Respect the repo's own rules (always, before any type rubric)

### Bundled per-repo files (check first)
If `references/<repo>.md` exists in this skill, it is the primary review guidance — follow its focus areas, output format, checklist, severity scale, and verdict vocabulary exactly. Layer the type rubric on top additively. Where they conflict, the repo file wins.

Currently bundled: `search-infra-connector.md` and `chat-retrieval.md` — both use ✅/❌ checklist, 🔴/🟠/🟡/🟢 severity, `APPROVE / REQUEST_CHANGES / NEEDS_DISCUSSION` verdict. Both reference the OpenAI Agents SDK; if `/tmp/openai-agents-sdk` isn't present, fetch docs via WebSearch/WebFetch or note it.

**Delivery override.** Bundled files may say "post inline comments" or "use gh pr comment" — those are for a write-capable reviewer. You (the subagent) render in chat only and emit the `SUGGESTIONS` block. The main flow posts; you never do.

### Repo files to read (repos without a bundled file)
For the 5 workspace repos under `~/Repositories/9fin/<repo>/`, use `Read`/`Glob`. For others, `get_file_contents` at the PR's head `ref`. Look for:
- `CLAUDE.md` (root and nested) — architecture/layering rules are review criteria.
- `CONTRIBUTING.md` / `.github/PULL_REQUEST_TEMPLATE.md` — check the PR body meets the template checklist.
- `CODEOWNERS` — note required reviewers; you can't approve on their behalf.
- `Makefile` + linter config (`ruff`/`black`/`flake8`, `.eslintrc`, `pre-commit-config.yaml`) — these own style; don't flag nits a configured linter catches.

Per-repo notes: `search-infra-connector` has detailed `CLAUDE.md` — defer to it. `chat-retrieval` has `chat`/`retrieval`/`common` layering. `aws-ssm-parameters` and `repos` are Terraform-only. Tooling varies — `uv`, Poetry, or `requirements.txt`; check before commenting on dependency mechanics.

---

## Severity tags & shared output rules

Default scale (use the repo file's scale and verdict vocabulary when one is defined):
- 🔴 **blocking** — must fix before merge (correctness bug, security hole, nonexistent ref, CVE hitting our usage).
- 🟡 **should-fix** — real issue, not strictly blocking (missing test, fragile edge case).
- 🔵 **nit** — optional polish.

Shared rules:
- Cite `file:line` so points are actionable; line numbers from the diff hunks.
- Omit severity sections with no findings. Zero findings → "No blocking or should-fix issues — looks mergeable." plus any nits.
- Lead with CI if it's failing.
- **Output frame — every `type-*.md` rubric:** a `## <kind> review — 9fin/<repo> #<num>` title, a meta line `<author> · <base> ← <head> · CI: <pass/fail/pending>` (plus type-specific extras), then the type's sections, and `### Verdict` last.
- Verdict vocabulary (`🟢 good to go` / `🟡 merge with care` / `🔴 hold`) is defined here and referenced from the type rubrics: always pair 🔴 with a concrete resolution; draft as inline suggestion when the fix is line-local (see `suggestions.md`).
- Keep the review under ~50–55 lines. For large PRs, cover the highest-risk files and note what was skipped.
- Don't invent bugs — "no evidence of issue X" is a valid finding; state it as such.
