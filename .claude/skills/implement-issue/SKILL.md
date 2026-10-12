---
name: implement-issue
description: Resolve one or more Linear tickets by delegating to one of three paths based on PR state. **No PR yet** → **pr-initiation**: implement the change and open a DRAFT GitHub PR. **PR exists but has a merge conflict with main** (`mergeStateStatus: "dirty"`) → **resolve-conflict**: fetch the merged commits landing since divergence, look up each conflicting commit's Linear ticket + PR to understand what merged and why, then merge/rebase and hand-resolve conflicts with full context. **PR exists and merges cleanly** → **pr-refinement**: fetch its review comments and refine the branch to address them. Accepts a single ticket, a comma or space-separated list (`/implement-issue DOCS-1052,DOCS-1059`), or a `multiSelect: true` picker over your current-cycle Retrieval issues. Every ticket runs its own pipeline in parallel — reads the ticket as the spec, checks for an existing PR (deriving the repo from it if found), detects its mergeable state, delegates to the appropriate path, and always runs a boolean-only verify pass (timestamp, draft state, threads resolved, summary comment, labels) once the PR was mutated. Outcomes are relayed as each ticket's verify lands — no barrier between tickets. Uses isolated git worktrees on `IDENTIFIER-brief-name` branches with Conventional Commits. If the ticket links a Sentry issue, pulls its error + root-cause context. Org is always 9fin. Triggers when the user runs `/implement-issue`, or asks things like "resolve DOCS-904", "implement these tickets", "fix the Sentry issue on that ticket", "work on this Linear ticket", "open a PR for DOCS-904", "turn this Linear ticket into a pull request", "address the PR review comments", "fix the review feedback", "refine the PRs for DOCS-904 and DOCS-905", "resolve the merge conflict on DOCS-904", or "verify the PR I just opened".
allowed-tools:
  - AskUserQuestion
  - Agent
  - Read
  - Grep
  - Glob
  - Contains simple_expansion
  - Contains command_substitution
  - Contains subexpressions
  - Contains unquoted_variable_expansion
  - mcp__linear__get_issue
  - mcp__linear__list_comments
  - mcp__linear__list_diffs
  - mcp__linear__get_user
  - mcp__linear__save_issue
  - mcp__sentry__get_sentry_resource
  - mcp__sentry__search_issues
  - mcp__sentry__search_issue_events
  - mcp__sentry__analyze_issue_with_seer
  - Bash(git fetch:*)
  - Bash(git push:*)
  - Bash(git branch:*)
  - Bash(git rev-parse:*)
  - Bash(git symbolic-ref:*)
  - Bash(git log:*)
  - Bash(gh repo view:*)
  - Bash(gh pr create:*)
  - Bash(gh pr edit:*)
  - Bash(gh pr list:*)
  - Bash(gh pr view:*)
  - Bash(gh api:*)
  - Bash(gh auth status:*)
  - Bash(jq:*)
  - Bash(bash /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/implement-issue/scripts/setup-worktree.sh:*)
  - Bash(bash /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/implement-issue/scripts/setup-refinement-worktree.sh:*)
  - Bash(bash /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/implement-issue/scripts/london-timestamp.sh:*)
  - Edit(/Users/rainwu/Repositories/9fin/.implement-issue-worktrees/**)
  - Write(/Users/rainwu/Repositories/9fin/.implement-issue-worktrees/**)
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 4.8.0
  category: developer-workflow
  tags: [linear, github, sentry, pull-request, draft-pr, worktree, conventional-commits]
  mcp-server: linear
---

# Resolve Issue
Orchestrator: pick one or more tickets → for each ticket in parallel {check for existing PR + its mergeable state → read context → delegate to **pr-initiation**, **resolve-conflict**, or **pr-refinement** → always verify whenever the delegate mutated the PR} → relay each verify report as it lands. Main thread never edits files directly. Org always `9fin`. **Multi-ticket runs are always independent** — no barrier between tickets: each ticket's R1/R3/R4 subagents fire on their own timeline, notifications arrive out-of-order, and each outcome is relayed the moment its verify completes. Do NOT batch results waiting for slower siblings.

## Rules
1. **Single gate, at the end.** No plan approval — but the planner may surface uncertainties/trade-offs for the user (Phase 1b). The only commit/push gate is the diff + quality report.
2. **Quality proven.** `make pre-commit` and `make test` must pass before committing.
3. **Order:** ticket → read ticket (repo from description) + Sentry → PR check → delegate.
4. **Branch:** `IDENTIFIER-brief-name`. Never delete remote branches.
5. **Linear + Sentry read-only, one exception.** No comments. The **only** allowed Linear write is a single status transition — after `pr-initiation` opens a new draft PR (§ Commit step 5), advance the ticket from `Todo` / `Backlog` → `In Progress` via `mcp__linear__save_issue { id: <TICKET-ID>, state: "In Progress" }`. Only that transition — never advance from `In Progress` / `In Review` / any other state. `pr-refinement` and `resolve-conflict` do NOT touch ticket status. Sentry stays read-only always.
6. **IaC over direct cloud edits.** Cloud resources change via IaC (Terraform / SSM-param YAML), never by hand — `.tf` and `aws-ssm-parameters` YAML edits are IN scope and the encouraged path. Forbidden: bypassing IaC — no `terraform apply`, no `aws` CLI writes, no direct ES / SSM API mutations, no console changes leaving Terraform drifting from cloud state. `repos` (the repo-of-repos) is infra-only and out of scope — stop if a ticket lives there. Requirements before refactoring.
7. **Commit after gate.** `git -c commit.gpgsign=false commit`. Conventional Commits: `<type>: <TICKET-ID> <summary>`. **Strictly one line — no body**, imperative, ideally under ~72 characters. Pass it with a single `-m`; never a second `-m`, a heredoc, or `-F <file>` — those are what produce a body. The reasoning belongs in the PR description.
8. **Read `<repo>/CLAUDE.md`** before planning or implementing.
9. **No `cd <path> && …` compounds.** Use `git -C` / `make -C` or a separate Bash call whose cwd is the worktree — chaining `cd` with an output redirect trips Claude Code's `cd-compound-redirect` safety and blocks the run.
10. **No inline `$VAR` / `$(...)` / `<(...)` in Bash calls.** Worktree setup is delegated to bundled scripts under `scripts/` (invoked with literal args); ad-hoc Bash must pass literal paths. `$VAR` outside quotes trips `Command contains unquoted variable expansion`, `$(...)` trips `Command contains subexpressions`, `<(...)` / `>(...)` trips `process_substitution`. Write intermediates to the scratchpad and read them back in a second call. These classifiers *are* allowlisted for this skill (`Contains simple_expansion` etc. in `allowed-tools`), so a legitimate one-off won't block the run — but prefer the clean shape: the rule suppresses the prompt, not the hazard.

Repos: `chat-retrieval` · `search-infra-connector` · `document-extraction` · `aws-ssm-parameters` · `repos` (out of scope). Clones at `/Users/rainwu/Repositories/9fin/<repo>`.

## Steps
### 1 — Pick the ticket(s)
Parse `$ARGUMENTS` first — the message can name **one or more** tickets, comma or space-separated (e.g. `DOCS-1052,DOCS-1059` or `DOCS-1052 DOCS-1059`). Every matched `<TEAM>-<NUMBER>` token is a ticket. Trim/split on commas + whitespace, dedupe, use the list as-is (no picker).

If `$ARGUMENTS` names no tickets, spawn **`secretary`** with `run_in_background: true` — the main session must not block on Linear queries. Prompt: list open Retrieval current-cycle issues assigned to Rain via `mcp__linear__list_issues`; before returning, correlate each candidate to any existing PR via `mcp__linear__list_diffs` (`query=<TICKET-IDENTIFIER>`) — Linear's GitHub integration surfaces PR number, URL, source branch, head SHA and draft status directly; do NOT fall back to `gh pr list` bash scans. Ack one line — e.g. `Kicked off secretary to pull your current-cycle tickets — I'll relay the picker when it lands.` — then end the turn. Task-notification resumes this flow.

Render the candidates as a **markdown table** first, then present the picker:

| ID | Title (~60 chars) | State | Priority | PR |
|---|---|---|---|---|
| `<ID>` | `<title>` | Linear workflow state (Backlog / Todo / In Progress / In Review …) | Urgent / High / Medium / Low / — if unset | `#<n> [draft]` or `—` |

Then `AskUserQuestion` **`multiSelect: true`** (`header: "Tickets"`, up to 4 picks with concise labels `<ID> <short-title>`; overflow to `Other`, which accepts a comma-separated list). If any chosen ticket has a PR → store PR metadata (number, repo, branch, URL) keyed by ticket ID. Once the list is settled (single or multiple), continue with Step 2 **per ticket in parallel** — kick off Step 2's Linear read + Step 3's PR check for every ticket in one message, then fan out Step 4's delegate per ticket independently. Never barrier across tickets: as each ticket's R1/R3/R4 completes, relay its result the moment it lands and move that ticket to Step 5.

### 2 — Read ticket + extract repo + Sentry context
`mcp__linear__get_issue` (includeRelations) + `list_comments`. Extract repo from the `#### Repository` section of the ticket description — it is always there. Confirm local clone exists. Render: identifier, title, description, acceptance criteria, blockers. Derive branch name if not already known from a PR. Scan for linked `sentry.io` URL → `get_sentry_resource` + optionally `analyze_issue_with_seer`.

### 3 — Check for existing PR + mergeable state
Skip if already known from the picker (Step 1). Otherwise call `mcp__linear__list_diffs` with `query=<TICKET-ID>` (optionally `owner=9fin`, `repo=<repo-from-Step-2>` to narrow) — it returns any linked PR with `number`, `url`, `sourceBranch`, `headSha`, `status` and `mergeStatus` in one shot. Filter to open (`status != "merged"` and not `closed`); ignore closed/merged. PR found → store metadata from the diff record. No diff for this ticket → treat as "no PR" (do **not** fall back to a `gh pr list` scan — Linear's GitHub webhook is the source of truth). **When a PR is found, also fetch its authoritative mergeable state** via `gh pr view <n> --repo 9fin/<repo> --json mergeable,mergeStateStatus`. `mergeStateStatus == "dirty"` means an actual textual conflict with `main` — route to resolve-conflict at Step 4. Linear's `mergeStatus: "blocked"` is ambiguous (branch-protection vs conflict) and must not be used as the routing signal on its own.

### 4 — Delegate (three-way)
- **No PR** → Read and follow `references/pr-initiation.md`.
- **PR with `mergeStateStatus: "dirty"`** (actual conflict) → Read and follow `references/resolve-conflict.md`.
- **PR without conflicts** → Read and follow `references/pr-refinement.md`.

Each path returns the literals the verifier needs (PR number/URL, `<repo>`, branch, head SHA, `<timestamp>`, resolved-thread IDs + summary-comment URL — the resolved-thread list is empty on initiation and on resolve-conflict rounds). Step 5 runs unconditionally once those literals exist.

### 5 — Verify (always, whenever a PR was changed)
Runs unconditionally whenever Step 4 mutated the PR — i.e. initiation § Commit opened a draft, or refinement R6 pushed a new commit / edited the PR / resolved threads. No gate, no user prompt. Execute [`references/verify.md`](references/verify.md) using the literals from Step 4, print its boolean-only report block, then go to Step 6. Read-only — never re-push, never resolve threads, never edit the PR. Skip Step 5 only if the delegated path aborted before any PR write happened (blocked, discarded, or "commit don't push" chosen at the gate). **Multi-ticket runs:** print each ticket's block the moment its Step 4 finishes, never batched, headed `### Verification — PR #<n> (<TICKET-ID>)`.

### 6 — Track CI (background, whenever a commit was pushed)
Follow [`references/ci-tracking.md`](references/ci-tracking.md). A background `quality-inspector` watches the PR's checks, then the turn ends. If anything fails, a background `anomaly-investigator` digs into it. In-scope root causes loop back as a CI-fix round through `arch-designer`, with the commit gate intact; out-of-scope ones go to Rain to decide.

## Failure modes
| Situation | Action |
|---|---|
| `gh` not authenticated | `! gh auth login` |
| GitHub SAML / 403 | Report; give manual command |
| Branch on origin, no PR | Surface; ask continue or stop |
| Commit hook fails | Report; fix message; retry |
| Push or `gh pr create` fails | Report the error; give the retry command |
| PR exists, no review comments | Offer pr-initiation or stop |
| PR exists, branch deleted | Offer re-create or start fresh |
| Agent unavailable | Stop; no inline fallback |
| Edits blocked | `permissionMode: acceptEdits` in frontmatter; restart |
| Plan requires running `terraform apply` / `aws` CLI writes | Stop; generate the commands, don't run them |
