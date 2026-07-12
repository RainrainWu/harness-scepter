---
name: implement-issue
description: Resolve a Linear ticket by implementing the change and opening a DRAFT GitHub PR in a 9fin repo (the **pr-initiation** path) — or, if a PR already exists for the ticket, fetch its review comments and refine the branch to address them (the **pr-refinement** path). If no ticket is named, lists your current-cycle Retrieval issues to pick from. Reads the ticket as the spec, checks for an existing PR (deriving the repo from it if found), then delegates to the appropriate path. Whenever the PR was mutated, always runs a boolean-only verify pass (timestamp, draft state, threads resolved, summary comment, labels) — no user prompt. Uses isolated git worktrees on `IDENTIFIER-brief-name` branches with Conventional Commits. If the ticket links a Sentry issue, pulls its error + root-cause context. Org is always 9fin. Triggers when the user runs `/implement-issue`, or asks things like "resolve DOCS-904", "implement this ticket", "fix the Sentry issue on that ticket", "work on this Linear ticket", "open a PR for DOCS-904", "turn this Linear ticket into a pull request", "address the PR review comments", "fix the review feedback", "refine the PR for DOCS-904", or "verify the PR I just opened".
allowed-tools:
  - AskUserQuestion
  - Agent
  - Read
  - Grep
  - Glob
  - mcp__linear__get_issue
  - mcp__linear__list_comments
  - mcp__linear__get_user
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
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 4.4.0
  category: developer-workflow
  tags: [linear, github, sentry, pull-request, draft-pr, worktree, conventional-commits]
  mcp-server: linear
---

# Resolve Issue

Orchestrator: pick ticket → check for existing PR → read context → delegate to **pr-initiation** or **pr-refinement** path → always verify (whenever the delegate mutated the PR). Main thread never edits files directly. Org always `9fin`.

## Rules

1. **Single gate, at the end.** No plan approval — but the planner may surface uncertainties/trade-offs for the user (Phase 1b). The only commit/push gate is the diff + quality report.
2. **Quality proven.** `make pre-commit` and `make test` must pass before committing.
3. **Order:** ticket → read ticket (repo from description) + Sentry → PR check → delegate.
4. **Branch:** `IDENTIFIER-brief-name`. Never delete remote branches.
5. **Linear + Sentry read-only.** No status changes, no comments.
6. **Code-only scope.** No IaC/cloud changes. `aws-ssm-parameters` and `repos` are infra-only — stop if needed. Requirements before refactoring.
7. **Commit after gate.** `git -c commit.gpgsign=false commit`. Conventional Commits: `<type>: <TICKET-ID> <summary>`.
8. **Read `<repo>/CLAUDE.md`** before planning or implementing.
9. **No `cd <path> && …` compounds.** Use `git -C` / `make -C` or a separate Bash call whose cwd is the worktree — chaining `cd` with an output redirect trips Claude Code's `cd-compound-redirect` safety and blocks the run.
10. **No inline `$VAR` / `$(...)` in Bash calls.** Worktree setup is delegated to bundled scripts under `scripts/` (invoked with literal args). Ad-hoc Bash must pass literal paths — `$VAR` outside quotes trips `Command contains unquoted variable expansion` and `$(...)` trips `Command contains subexpressions`.

Repos: `chat-retrieval` · `search-infra-connector` · `document-extraction` · `aws-ssm-parameters` (infra) · `repos` (infra). Clones at `/Users/rainwu/Repositories/9fin/<repo>`.

## Steps

### 1 — Pick the ticket
If message named a ticket, use it. Otherwise spawn **`secretary`** (foreground) to list open Retrieval current-cycle issues assigned to Rain via `mcp__linear__list_issues`. Before presenting the picker, batch-check open PRs across `chat-retrieval`, `search-infra-connector`, `document-extraction` using `gh pr list --state open` filtered by each identifier prefix.

Render the candidates as a **markdown table** first (so Rain can scan them at a glance), then present the picker:

| ID | Title | State | Priority | PR |
|---|---|---|---|---|
| `<ID>` | `<title>` | `<state>` | `<priority>` | `#<n> [draft]` or `—` |

- Truncate titles at ~60 chars.
- `State` = Linear workflow state (Backlog / Todo / In Progress / In Review …).
- `Priority` = Urgent / High / Medium / Low / — (blank if unset).
- `PR` column shows the PR number + `[draft]` marker if applicable; `—` if none. Link is unnecessary — the picker follows.

Then `AskUserQuestion` (`header: "Ticket"`, up to 4 picks with concise labels `<ID> <short-title>`; overflow to `Other`). If chosen ticket has a PR → store PR metadata (number, repo, branch, URL).

### 2 — Read ticket + extract repo + Sentry context
`mcp__linear__get_issue` (includeRelations) + `list_comments`. Extract repo from the `#### Repository` section of the ticket description — it is always there. Confirm local clone exists. Render: identifier, title, description, acceptance criteria, blockers. Derive branch name if not already known from a PR. Scan for linked `sentry.io` URL → `get_sentry_resource` + optionally `analyze_issue_with_seer`.

### 3 — Check for existing PR
Skip if already known from the picker (Step 1). Otherwise `gh pr list --repo 9fin/<repo> --state open` filtered by `headRefName` starting with `<TICKET-ID>`. PR found → store metadata.

### 4 — Delegate
- **Existing PR** → Read and follow `references/pr-refinement.md`.
- **No PR** → Read and follow `references/pr-initiation.md`.

The delegated path returns literals the verifier needs (PR number/URL, `<repo>`, branch, head SHA, `<timestamp>`, resolved-thread IDs + summary-comment URL for refinement). Step 5 runs unconditionally once those literals exist.

### 5 — Verify (always, whenever a PR was changed)
Runs unconditionally whenever Step 4 mutated the PR — i.e. initiation Step 8 opened a draft, or refinement R6 Step 8 pushed a new commit / edited the PR / resolved threads. No gate, no user prompt. Execute [`references/verify.md`](references/verify.md) using the literals from Step 4, print its boolean-only report block, then end turn. Read-only — never re-push, never resolve threads, never edit the PR. Skip Step 5 only if the delegated path aborted before any PR write happened (blocked, discarded, or "commit don't push" chosen at the gate).

## Failure modes

| Situation | Action |
|---|---|
| `gh` not authenticated | `! gh auth login` |
| GitHub SAML / 403 | Report; give manual command |
| Branch on origin, no PR | Surface; ask continue or stop |
| Commit hook fails | Report; fix message; retry |
| Push fails before PR | Report git error |
| `gh pr create` fails after push | Report; give retry command |
| PR exists, no review comments | Offer pr-initiation or stop |
| PR exists, branch deleted | Offer re-create or start fresh |
| Agent unavailable | Stop; no inline fallback |
| Edits blocked | `permissionMode: acceptEdits` in frontmatter; restart |
| Ticket needs infra | Stop; point to infra repo |
