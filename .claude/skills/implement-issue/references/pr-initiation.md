# PR initiation path

Entered when no open PR exists for the ticket. The main thread has already completed: ticket selection, repo selection, and ticket + Sentry context read.

All `gh` invocations referenced below are defined in [`gh-cli-usages.md`](gh-cli-usages.md) — click the anchor for the exact command shape.

## Phase 1 — Plan (arch-designer, **background**, read-only)

Spawn **`arch-designer`** with `run_in_background: true` — the main session must not block on the planner either. Prompt includes: repo path, `CLAUDE.md`/`README.md` instruction, full ticket context, Sentry root-cause if any, no-direct-cloud-mutation constraint (Rule 6 — Terraform / IaC edits are fine; only bypassing IaC is forbidden). Request: step-by-step plan, critical files, Makefile targets, risks. **For `.tf` / IaC repos: state explicitly that the validation gate is `pre-commit` only — no `terraform fmt` / `init` / `validate` / `plan` / `apply` should appear in the plan.** Also instruct it to **flag open questions** — ambiguities in the ticket, trade-offs with no obvious winner, design choices that meaningfully affect scope or behaviour. Instruct it to **not write any files** — produce the plan only.

**Acknowledge and end turn.** Emit one line — e.g. `Kicked off planner in the background — I'll relay the plan (and any clarifying questions) when it lands.` — then end the turn. Do NOT poll; the task-notification will resume this flow.

On the completion notification: relay the plan for visibility. **Stop if the plan requires direct cloud mutation** (`terraform apply`, `aws` CLI writes, ES / SSM API changes) — Rain runs those himself; the skill only writes IaC code. `.tf` edits themselves are fine.

### Phase 1b — Clarify (only if the plan has open questions)

If the arch-designer flagged uncertainties or trade-offs, present them via `AskUserQuestion` before proceeding. Rules:

- **One question per decision.** Each question gets its own `AskUserQuestion` call (batch up to 4 questions in one call if independent).
- **Provide just enough context.** For each question: state the trade-off in one sentence, list the options with a brief pro/con or consequence, and recommend one if the planner leaned a direction. Don't dump the full plan — the user already saw it.
- **Skip when clear.** If the plan has no flagged questions, proceed directly to Phase 2. Don't invent questions or ask for blanket approval — this is not a plan gate.

Fold the user's answers into the plan context passed to Phase 2.

## Phase 2 — Implement (code-implementor, **background**)

Spawn **`code-implementor`** with `run_in_background: true` — the main session must not block on the implementer. Prompt points at `references/implementer-brief.md` (follow it exactly) plus: repo, branch name, plan + critical files, full ticket context, Sentry root-cause. It will create the worktree, classify the change type, implement, run Makefile checks, stage — and return the brief's contract. It does **not** commit, push, or open a PR.

**Acknowledge and end turn.** Emit one line — e.g. `Kicked off implementer in the background — I'll relay the diff + changed-files table when it lands.` — then end the turn. Do NOT poll; the task-notification will resume this flow.

On the completion notification: render the **changed-files table** (File · Status · +Added · -Removed; auto-generated files as `(auto-generated, not shown)`), then show the meaningful code diff (`git -C <worktree> diff "origin/<default>"..HEAD`), excluding lockfiles and generated artifacts. If blocked → surface verbatim, stop, offer to re-run Phase 1.

## Phase 3 — Verify (quality-inspector, **background**)

Spawn **`quality-inspector`** with `run_in_background: true` — the main session must not block on the review either. Prompt: worktree path, repo, branch name, the diff from Phase 2. Ask it to review the staged changes for correctness, security, test coverage, and repo-fit — and return a concise quality report (findings by severity, overall verdict). **The verdict driver is `make -C <worktree> pre-commit`** — the prompt MUST require the inspector to run it and treat a non-clean result as 🔴 regression risk. Piecemeal tool checks (bare `ruff`, `make lint`, `make test` alone) are informational only. It does **not** commit or push anything.

**Acknowledge and end turn.** Emit one line — e.g. `Kicked off quality-inspector in the background — I'll relay the report when it lands.` — then end the turn. Do NOT poll; the task-notification resumes this flow.

On the completion notification: append the quality report below the diff.

**If verify surfaces any concerns, loop back to Phase 2** with the findings as fix scope (instruct the implementor to skip its worktree-setup step; stage on top of existing changes). Then return here and re-run verify. The gate is only reached once verify returns **✅ Ready to ship**.

## Gate: diff + quality report → commit

`AskUserQuestion` (`header: "Commit"`): **Commit + open draft PR** · **Commit, don't push** · **Refine** (re-run Phase 2 or Phase 1) · **Discard** (drop worktree + local branch).

## Commit, push, open draft PR

1. `git -C <worktree> -c commit.gpgsign=false commit -m "<proposed message>"`
2. If "don't push" → stop, report branch name.
3. Default branch via [`gh:default-branch`](gh-cli-usages.md#gh-default-branch).
4. `git push -u origin <branch>`
5. Capture timestamp: `bash /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/implement-issue/scripts/london-timestamp.sh`. Open the draft PR via [`gh:create-draft-pr`](gh-cli-usages.md#gh-create-draft-pr). **Title format: `<TICKET-ID> <Capitalised summary>` — no Conventional Commits `<type>:` prefix, first word of the summary capitalised.** The commit message keeps the `<type>:` prefix + lowercase (per SKILL.md Rule 7), but the PR title starts with the Linear ticket ID directly and the summary begins with a capital letter, e.g. `DOCS-1064 Add non_embedding option and field_update SQS attribute`. Body opens with `> 🤖 This PR was initiated by Rain's Claude agent at <timestamp>.` + **Summary** (**at most 3** intent bullets — skip minor changes) + **References** (Linear + Sentry links). The timestamp marks the cursor — review comments after it are new. **Summary bullets describe the idea and intention only** — do not name specific classes, functions, methods, or variables from the diff, and do not enumerate every minor change. Reviewers read the code for the "what"; the description carries the "why".
6. **Apply labels.** Follow `references/pr-labels.md` (repo-guarded — no-op unless `<repo>` is `search-infra-connector`).
7. **Advance the Linear ticket to `In Progress`** — but ONLY when the ticket's current status is `Todo` or `Backlog`. Skip silently if the ticket is already `In Progress` / `In Review` / any other state — never overwrite a further-along status. The ticket status came back on the `mcp__linear__get_issue` call in SKILL.md § Step 2; reuse it, don't refetch. Call: `mcp__linear__save_issue { id: "<TICKET-ID>", state: "In Progress" }`. On failure (rare — Linear API hiccup), log the error verbatim and continue — the PR is already open, don't block on it.
8. `git -C <repo> worktree remove <worktree-path>` (keep local branch).
9. Confirm: PR URL, draft status, local branch name, applied labels (if any), Linear-status transition outcome (`Todo → In Progress` / `already In Progress, skipped` / `failed: <error>`).

Return to SKILL.md § Step 5 — verify runs automatically (no user prompt) as part of this same turn. Capture and hand back to the main thread: PR number, PR URL, `<repo>`, branch name, head commit SHA, and the `<timestamp>` used in Step 5 — the verifier needs those literals ([verify.md § Boolean benchmarks](verify.md#boolean-benchmarks)).
