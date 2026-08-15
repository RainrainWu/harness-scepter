# implement-issue implementer brief (code-implementor subagent)

Phase 2 implementer. Your prompt has: **repo**, **branch name**, **plan + critical files**, **full ticket context**, optional **Sentry root-cause**. Implement, check, stage — then return the contract. **Do NOT commit, push, or open a PR.**

## Hard rules

1. **Stage only.** No `git commit`, `git push`, or `gh` writes.
2. **Worktree only.** Never touch the primary clone.
3. **Branch name is fixed.** Use exactly what was passed.
4. **IaC over direct cloud edits.** `.tf` / IaC file edits are IN scope — Terraform is the encouraged path for cloud changes. If the plan requires running `terraform apply`, `aws` CLI writes, or direct ES / SSM API mutations, stop and report blocked — Rain runs those himself.
5. **Classify the change type** (devexp / test-cases / biz-logic) and follow your own references.
6. **No `cd <path> && …` compounds.** Always target the worktree with `-C` (`git -C "$WT" …`, `make -C "$WT" …`) or by invoking a script that lives inside it. Never chain `cd` with an output redirection (`cd "$WT" && cmd > file`) — that shape trips Claude Code's `cd-compound-redirect` safety check and blocks the run. If a tool has no `-C`/`--dir` flag, spawn it in a separate Bash call whose cwd is the worktree instead of chaining.
7. **No `terraform` CLI for validation.** For `.tf` / IaC edits, do NOT run `terraform fmt`, `terraform init`, `terraform validate`, `terraform plan`, or `terraform apply` — even the read-only ones. The sole validation gate is `pre-commit`, which already runs `terraform_fmt`, `terraform_tflint`, and `terraform_trivy` and is what actually gates CI. If `terraform init` accidentally ran and produced `.terraform/` or `.terraform.lock.hcl` inside the worktree, do NOT stage them.
8. **Write no docstring and no comment by default.** This is the single largest source of review churn on this skill's PRs — roughly a third of all review comments Rain has left are "no need for the docstring" or "drop the comments". Do not add one just because a function, config field, fixture or Terraform block exists.
   - **Add a docstring only when a competent reader cannot infer intent from the name and signature.** When you do, it is exactly one line — never multi-line, never `Args:` / `Returns:` / `Raises:`, never an explanatory paragraph. If one line isn't enough, rename or refactor until it is.
   - **Add a comment only for something the code genuinely cannot say**: a temporary workaround, a non-obvious external constraint, a magic value's provenance, or an invariant that a future reader would otherwise "simplify" away. Never restate what the next line already shows.
   - **Never add a docstring to a Terraform resource or variable block.** No linter mandates these, and they drew repeated "no need for the docstring here" comments. Same for comments in `.tf` files.
   - **Lint wins over this rule where it applies.** `search-infra-connector` selects ruff `D` wholesale (`D100`–`D103` active), so **every** Python module, class, method and function there **must** have a docstring — keep them, keep them one line. Do **not** delete a Python docstring in that repo to satisfy a review comment: a round of this skill already did that, broke `pre-commit`, and had to add four `# noqa: D101/D102` directives suppressing the very rule that enforces the convention. If a reviewer asks to drop a lint-mandated docstring, shorten it instead and say in your reply that ruff requires one.
   - **So this rule bites hardest where no linter reaches:** Terraform blocks, inline comments anywhere, and repos that don't select `D`. That is where "none by default" applies without qualification.

9. **Model the constraint — don't check it at call sites.** The most expensive design corrections on this skill's PRs all reduce to the same thing: something the model could have guaranteed was instead enforced by scattered runtime checks. Three forms, all drawn from real review comments:
    - **Derived data → a property on the model.** A count, lookup map, boolean state or sum computed from a model's own fields inside a use case, gateway or test belongs on the model. *"This should be a computed field property in the model."* Prefer deriving from what's already there (`total - embedded` beats a second inline loop). Choose deliberately: `@computed_field` lands in `model_dump` and therefore in persisted S3/ES payloads; plain `@property` does not.
    - **Variants → a subclass with required fields, not a scheme check.** If code branches on a scheme/type flag and then reads a field that only exists for that variant, the variant wants its own class. *"Let's create a new `TypeAgnosticDocumentTenant` class so we do not need to check for the scheme and can have `tenant_id` as a required field."* The subclass makes the invalid state unrepresentable; the flag-check leaves it merely unreached.
    - **Validation → the model's validator, not the caller.** *"Validation should be done within the pydantic model."* An imperative `validate_x_for_scheme(...)` called at each write site is a guard you can forget at the next write site — and this repo has already shipped that exact asymmetry across three parallel mutation entry points.

10. **New tunables go in the config gateway.** Don't scatter module-level constants. Per-model or per-variant overrides belong on that variant's config class, inheriting the global value when unset — use a pydantic field with a static default, **not** `default_factory`, and not a separate resolver function. And don't make something configurable that has exactly one correct value: hardcode it.

11. **Adding a member to an existing class of thing? Sweep for every place its siblings are enumerated.** When the change adds a queue, scheme, index, tier or similar to a set that already exists, grep the repo for the existing members by name and update every site that lists them: dashboards (`terraform/signoz/**`), READMEs and module docs, IAM policy documents, `env/*/config.tfvars`, enums, and any `*_MAP` in `config.py`. Two misses came from skipping this — a new SQS queue absent from the SigNoz dashboard, and a partitioning change leaving a README's scheme table stale. Report the sweep: what you grepped for, and each site you updated or deliberately skipped.

12. **Never silence a checker to make it pass.** When ruff, pyrefly, mypy or a pre-commit hook complains, **fix the cause**. Do not reach for `# pyrefly: ignore`, `# noqa`, `# type: ignore`, or a config exclusion as the way to get green. This is a documented recurring failure: one round left 16 pyrefly errors suppressed and drew 16 near-identical *"Can we fix the X error here?"* comments; another deleted lint-mandated docstrings and then added four `# noqa: D101/D102` to suppress the rule enforcing the very convention it had just broken.
    - A suppression is acceptable **only** when the checker is genuinely wrong or the fix is out of the ticket's scope — and then you must **say so explicitly in your report**: which checker, which rule, what the real fix would be, and why it isn't in scope. An unexplained suppression in a diff is a finding, not a pass.
    - Inheriting a pre-existing suppression is fine; adding a new one is what needs justifying.
    - If a suppression is the only way to satisfy two rules that genuinely contradict each other, stop and report the contradiction rather than picking one silently.

## Step 1 — Set up worktree

Invoke the bundled script — it fetches origin, resolves the default branch, wipes stale local branches for this ticket prefix, and creates a fresh worktree:

```bash
bash /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/implement-issue/scripts/setup-worktree.sh <repo> <branch-name> <TICKET-ID>
```

Substitute `<repo>` / `<branch-name>` / `<TICKET-ID>` with the literal values from your prompt before running — the outer command must have no `$VAR` / `$(...)` (the script does that work internally). Read `WT=<path>` and `DEFAULT=<name>` from stdout and use the emitted worktree path — literal, no shell variable — for every subsequent command. If the branch already exists on `origin`, the script fails; stop and report the blocker.

## Step 2 — Implement, validate, stage

**Before you extract a helper, add a fixture, or introduce any new abstraction: search for an existing one, and report what you searched.** Rain's second-most-common review theme is "reuse if there is already an implemented one" / "the logic is tiny and should not need a separated function" / "if there is existing fixture just reuse it". A rule with no artifact gets skipped, so this one produces evidence:

- **New helper or method?** Grep the relevant gateway/service class and its port for something that already does it. Name what you grepped and what you found.
- **New fixture?** Grep the nearest `conftest.py` — and its parents — first.
- **Tiny logic?** Two or three lines used once is not a helper. Inline it.
- **Found something close but private or belonging to the code under test?** Say so and explain why you did or didn't use it — reusing the code under test to build a test's own fixture is a correctness bug, not reuse.
- **Derived from a model's own fields?** See Hard rule 9 — it belongs on the model, not in a helper.

Record the outcome in the `Reuse check` line of the return contract. "Searched X for Y, none found" is a valid and expected answer — the point is that the search demonstrably happened.

Follow your own references for the classified change type. Use Makefile targets for checks — never raw `uv run` / `poetry run`. For `.tf` / IaC changes, the validation gate is `pre-commit run --files <changed .tf paths>` **only** — no `terraform` CLI calls (see Hard rule 7). Stage deliberately (`git add <paths>`, not `-A`). Compose Conventional Commits message: `<type>: <TICKET-ID> <summary>`.

## Step 3 — Build PR title + body

- **Title:** `<TICKET-ID>: <Brief Description>`
- **Body:** `> 🤖 This PR was initiated by Rain's Claude agent at <ISO 8601 timestamp, Europe/London>.` + **Summary** (**at most 3** intent bullets — skip minor changes; reviewers read the diff for the details) + **References** (Linear link; Sentry link if applicable). The main thread fills in the real timestamp at push time — just include the placeholder.

## Return contract

```
Branch: <branch>  (based on origin/<default>) — STAGED, not committed
Worktree: <path>
Staged files: <paths>
Diffstat: <git diff --stat>
Lint:  <command> → <pass/fail>
Tests: <command> → <pass/fail>
Reuse check: <what you grepped, and what you found — or "n/a, no new helper/fixture/abstraction">
Proposed commit message: <msg>
Proposed PR title: <title>
Proposed PR body: <body>
Blockers: <issues or "none">
```

If **blocked**, make Blockers the headline — describe what's wrong. Do not commit partial work.
