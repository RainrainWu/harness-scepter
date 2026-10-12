# PR initiation path

Entered when no open PR exists for the ticket. The main thread has already completed: ticket selection, repo selection, and ticket + Sentry context read.

`gh` invocations are defined in [`gh-cli-usages.md`](gh-cli-usages.md). Every subagent below is spawned with `run_in_background: true` — the main session must never block on one. Ack in one line (e.g. `Kicked off planner in the background — I'll relay the plan when it lands.`) and end the turn; do NOT poll, the task-notification resumes the flow.

## Phase 1 — Plan (arch-designer, **background**, read-only)

Prompt includes: repo path, `CLAUDE.md`/`README.md` instruction, full ticket context, Sentry root-cause if any, the IaC constraint (Rule 6 — Terraform / IaC edits are fine; only bypassing IaC is forbidden). Request: step-by-step plan, critical files, Makefile targets, risks. **For `.tf` / IaC repos: state explicitly that the validation gate is `pre-commit` only — no `terraform fmt` / `init` / `validate` / `plan` / `apply` in the plan.** Instruct it to **flag open questions** (ticket ambiguities, trade-offs with no obvious winner, choices that meaningfully affect scope or behaviour) and to **write no files**.

**Require a `## Design decisions` section.** The planner states the **top 1–3 decisions it made**, each with the alternatives rejected and why, **even where it has a clear preference** — a planner that has settled on an approach never files it as an open question, so open questions alone leave the biggest choices invisible until review. Required whenever the ticket touches:

- **control flow or termination semantics** — how a loop, round, or retry ends
- **resource limits** — timeouts, caps, budgets, batch sizes, backoff
- **error/retry handling** — what is retried, what raises, what is swallowed
- **data-model shape** — new fields, properties, enums, or where derived values live
- **test architecture** — fixture design, parametrization strategy, what gets mocked

**One trigger overrides the list: no in-repo precedent to mirror.** Ask the planner to state plainly whether an existing sibling exists — another queue, scheme, gateway method, or test of the same shape — that this change can copy. If nothing does, that alone requires surfacing the design, whatever the topic: precedent, not diff size, is what predicts review cost.

On the completion notification: relay the plan for visibility. **Stop if the plan requires direct cloud mutation** (`terraform apply`, `aws` CLI writes, ES / SSM API changes) — Rain runs those himself; `.tf` edits themselves are fine.

### Phase 1b — Clarify (open questions **and** design decisions)

Both the planner's `Open questions` and its `## Design decisions` are gateable — a decision the planner made confidently is exactly the kind that gets reversed in review three rounds later.

- **One question per decision.** Each gets its own `AskUserQuestion` entry (batch up to 4 in one call if independent).
- **Ask about a design decision when reversing it later would mean reworking code**, not just renaming. Termination condition, retry policy, cap, fixture architecture qualify; a variable name does not.
- **Always ask when the planner found no precedent to mirror** — even if it sounds confident.
- **Provide just enough context.** The trade-off in one sentence, the options with their consequences, the planner's preference marked `(Recommended)`. Don't re-dump the plan.
- **Resolve what you can yourself.** If existing repo precedent settles a question, settle it, say so in one line, and don't ask.
- **Skip when genuinely clear.** No flagged questions and no load-bearing decisions → straight to Phase 2. Never invent questions or ask for blanket plan approval — this is not a plan gate.

Fold the user's answers into the plan context passed to Phase 2.

## Phase 2 — Implement (code-implementor, **background**)

Prompt points at `references/implementer-brief.md` (follow it exactly) plus: repo, branch name, plan + critical files, full ticket context, Sentry root-cause. It creates the worktree, classifies the change type, implements, runs Makefile checks, stages — and returns the brief's contract. It does **not** commit, push, or open a PR.

On the completion notification: render the **changed-files table** (File · Status · +Added · -Removed; auto-generated files as `(auto-generated, not shown)`), then show the meaningful code diff (`git -C <worktree> diff "origin/<default>"..HEAD`), excluding lockfiles and generated artifacts. If blocked → surface verbatim, stop, offer to re-run Phase 1.

## Phase 3 — Verify (quality-inspector, **background**)

Prompt: worktree path, repo, branch name, the diff from Phase 2. Ask it to review the staged changes for correctness, security, test coverage, and repo-fit, returning findings by severity + overall verdict. **The verdict driver is `make -C <worktree> pre-commit`** — the prompt MUST require the inspector to run it and treat a non-clean result as 🔴 regression risk. Piecemeal tool checks (bare `ruff`, `make lint`, `make test` alone) are informational only; they can pass while `pre-commit` still fails on a hook the naked tool didn't cover. It does **not** commit or push anything. On the completion notification: append the quality report below the diff. **If verify surfaces any concerns, loop back to Phase 2** with the findings as fix scope (instruct the implementor to skip its worktree-setup step; stage on top of existing changes), then re-run verify. The gate is only reached once verify returns **✅ Ready to ship**.

## Gate: diff + quality report → commit

`AskUserQuestion` (`header: "Commit"`): **Commit + open draft PR** · **Commit, don't push** · **Refine** (re-run Phase 2 or Phase 1) · **Discard** (drop worktree + local branch).

## Commit, push, open draft PR

1. `git -C <worktree> -c commit.gpgsign=false commit -m "<proposed message>"` — one line, no body, a single `-m` (SKILL.md Rule 7).
2. If "don't push" → stop, report branch name.
3. Default branch via [`gh:default-branch`](gh-cli-usages.md#gh-default-branch).
4. `git push -u origin <branch>`
5. Capture timestamp: `bash /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/implement-issue/scripts/london-timestamp.sh`. Open the draft PR via [`gh:create-draft-pr`](gh-cli-usages.md#gh-create-draft-pr). **Keep `--assignee rain-9fin`** — it is easy to drop when hand-rolling the invocation, and an unassigned PR falls off Rain's dashboard. **Title format: `<TICKET-ID> <Capitalised summary>`** — no Conventional Commits `<type>:` prefix (that stays on the commit message, per SKILL.md Rule 7), first word capitalised, e.g. `DOCS-1064 Add non_embedding option and field_update SQS attribute`.
   **Body is the `> 🤖 This PR was initiated by Rain's Claude agent at <timestamp>.` line, then exactly two sections and nothing else:** **Summary** (**at most 3** intent bullets) and **References** (**at most 3** links — Linear + Sentry). The timestamp marks the cursor — review comments after it are new. **Summary bullets describe the idea and intention only** — do not name specific classes, functions, methods, or variables from the diff, and do not enumerate every minor change. Reviewers read the code for the "what"; the description carries the "why".
   **No other sections, and no loose prose between them.** Not "Notes for reviewer", not "Post-merge actions", not "Why <file> is in here", not "Still suspended", not a standalone paragraph after the bullets — however useful the context feels, it is noise that pushes the diff down the page and reviewers skip it. Context that genuinely belongs somewhere goes in the commit message, an inline thread on the line it concerns, or chat with Rain. If a caveat seems too important to omit, it is a Summary bullet or it is not in the body.
6. **Apply labels.** Follow `references/pr-labels.md` (repo-guarded — no-op unless `<repo>` is `search-infra-connector`).
7. **Advance the Linear ticket to `In Progress`** — ONLY when its current status is `Todo` or `Backlog`. Skip silently if it is already `In Progress` / `In Review` / any other state; never overwrite a further-along status. Reuse the status from the `mcp__linear__get_issue` call in SKILL.md § Step 2, don't refetch. Call `mcp__linear__save_issue { id: "<TICKET-ID>", state: "In Progress" }`. On failure log the error verbatim and continue — the PR is already open, don't block on it.
8. `git -C <repo> worktree remove <worktree-path>` (keep local branch).
9. Confirm: PR URL, draft status, local branch name, applied labels (if any), Linear-status transition outcome (`Todo → In Progress` / `already In Progress, skipped` / `failed: <error>`).

Return to SKILL.md § Step 5 — verify runs automatically (no user prompt) in this same turn. Hand back to the main thread: PR number, PR URL, `<repo>`, branch name, head commit SHA, and the `<timestamp>` used ([verify.md § Boolean benchmarks](verify.md#boolean-benchmarks)).
