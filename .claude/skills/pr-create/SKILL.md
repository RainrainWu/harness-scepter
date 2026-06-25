---
name: pr-create
description: Turn a Linear ticket into a DRAFT GitHub PR in a 9fin repo. If no ticket is named, lists your current-cycle Retrieval issues to pick from. Reads the ticket as the spec, asks which repo, plans the change read-only, then implements it directly (no approval gate) via the strongest implementer subagent (`arch-designer`) in an isolated git worktree on an `IDENTIFIER-brief-name` branch, committing with a Conventional Commits message. Summarises the diff, then — only after you choose — pushes and opens a draft PR or refines further. If the ticket links a Sentry issue, pulls its error + root-cause context first so the PR is a real fix. Org is always 9fin. Triggers when the user runs `/pr-create`, or asks things like "open a PR for DOCS-904", "implement this ticket and raise a PR", "fix the Sentry issue on that ticket and draft a PR", or "turn this Linear ticket into a pull request".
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
  - Bash(gh pr view:*)
  - Bash(gh auth status:*)
  - Bash(jq:*)
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 3.0.0
  category: developer-workflow
  tags: [linear, github, sentry, pull-request, draft-pr, worktree, conventional-commits]
  mcp-server: linear
---

# PR Create

Three-phase pipeline: **arch-designer** plans → **code-implementor** implements in an isolated worktree → **quality-inspector** verifies. Main thread orchestrates, shows diff + quality report, gates the commit, then pushes and opens a draft PR. Org always `9fin`.

## Critical rules

1. **Two outward writes, one gate, at the end.** Only `git push` and `gh pr create --draft` — both only after user approves at the gate (Step 5). Never push before that; always draft.
2. **Main thread never edits files.** All changes are made by `code-implementor` in an isolated worktree it creates itself. If it can't be spawned, stop.
3. **No plan approval gate.** Plan is shown for visibility; implementation follows directly. The user's decision point is the diff + quality report (Step 5).
4. **Fixed order:** ticket → repo → read ticket + Sentry → Phase 1 plan → Phase 2 implement → Phase 3 verify → [diff + quality gate] → commit → push + draft PR.
5. **Branch:** `IDENTIFIER-brief-name` (e.g. `DOCS-957-lint-data-models`). Base off freshly-fetched default. Clean start: delete any same-prefix worktree + local branch first. Never delete remote branches.
6. **Linear + Sentry read-only.** No status changes, no comments, no `update_issue`.
7. **Code-only scope.** Source code, tests, docstrings, in-repo config only. No IaC, no cloud-resource changes. Repos `aws-ssm-parameters` and `repos` are infra-only — flag before planning. If infra is needed, stop and tell the user.
8. **Commit after gate.** `git -c commit.gpgsign=false commit -m "<msg>"`. Conventional Commits: `<type>: <TICKET-ID> <summary>`. No `cz`, no `-S`.

## Workspace repos

`chat-retrieval` · `search-infra-connector` · `document-extraction` · `aws-ssm-parameters` (infra-only) · `repos` (infra-only). Clones at `/Users/rainwu/Repositories/9fin/<repo>`.

## Steps

### 1 — Pick the ticket
If message named a ticket (identifier or Linear URL), use it. Otherwise spawn **`secretary`** (foreground) to list open Retrieval current-cycle issues assigned to Rain (identifier, title, state, nature). `AskUserQuestion` (`header: "Ticket"`, up to 4 quick picks, "Other" for any identifier).

### 2 — Repo
Priority: (1) triggering message; (2) ticket description `#### Repository` section; (3) `AskUserQuestion` with workspace repos. Confirm local clone exists.

### 3 — Read ticket + Sentry context
`mcp__linear__get_issue` (`includeRelations: true`) + `mcp__linear__list_comments`. Render: identifier, title, description, acceptance criteria, blockers. Derive branch name (Rule 5). If ticket is blocked by an open issue, surface it and ask to proceed.

**Linked Sentry issue?** Scan attachments/description/comments for a `sentry.io` URL. If found: `get_sentry_resource` → culprit, stack trace; optionally `analyze_issue_with_seer` for root-cause. Carry into Phases 1–2. Sentry error → note it, continue on Linear spec alone.

### Phase 1 — Plan (arch-designer, foreground, read-only)
Spawn **`arch-designer`** with: repo path, `CLAUDE.md`/`README.md` instruction, full ticket context, Sentry root-cause if any, code-only constraint (Rule 7). Request: step-by-step plan, critical files, Makefile targets, risks. Instruct it to **not write any files** — produce the plan only.

Relay plan for visibility, then proceed to Phase 2 immediately. **Stop if plan requires infra.**

### Phase 2 — Implement (code-implementor, foreground)
Spawn **`code-implementor`** with a prompt pointing at `references/implementer-brief.md` (follow it exactly) plus: repo, branch name, plan + critical files, full ticket context, Sentry root-cause. It will create the worktree, classify the change type, implement, run Makefile checks, stage — and return the brief's contract. It does **not** commit, push, or open a PR.

On return: render the **changed-files table** (File · Status · +Added · -Removed; auto-generated files as `(auto-generated, not shown)`), then show the meaningful code diff (`git -C <worktree> diff "origin/<default>"..HEAD`), excluding lockfiles and generated artifacts. If blocked → surface verbatim, stop, offer to re-run Phase 1.

### Phase 3 — Verify (quality-inspector, foreground)
Spawn **`quality-inspector`** with: worktree path, repo, branch name, the diff from Phase 2. Ask it to review the staged changes for correctness, security, test coverage, and repo-fit — and return a concise quality report (findings by severity, overall verdict). It does **not** commit or push anything.

Append the quality report below the diff. Then present the gate.

### 5 — Gate: diff + quality report → commit
`AskUserQuestion` (`header: "Commit"`): **Commit + open draft PR** · **Commit, don't push** · **Refine** (re-run Phase 2 or Phase 1) · **Discard** (drop worktree + local branch).

### 6 — Commit, push, open draft PR
1. `git -C <worktree> -c commit.gpgsign=false commit -m "<proposed message>"`
2. If "don't push" → stop, report branch name.
3. Default branch: `gh repo view 9fin/<repo> --json defaultBranchRef -q .defaultBranchRef.name`
4. `git push -u origin <branch>`
5. `gh pr create --repo 9fin/<repo> --draft --base <default> --head <branch> --assignee rainwu --title "<title>" --body "<body>"`. Body: `> 🤖 This PR was initiated by Rain's Claude agent.` + **Summary** (2–4 intent bullets) + **References** (Linear + Sentry links). Honour `.github/PULL_REQUEST_TEMPLATE.md` if present.
6. `git -C <repo> worktree remove <worktree-path>` (keep local branch).
7. Confirm: PR URL, draft status, local branch name.

## Failure modes

| Situation | Action |
|---|---|
| `gh` not authenticated | Tell user to run `! gh auth login` |
| GitHub SAML / 403 | Report verbatim; give manual `gh pr create` command |
| Branch already on origin | Surface it; show existing PR if any; ask to continue or stop |
| `git commit` hook fails | Report verbatim; fix message; retry (change still staged) |
| Push fails before PR | Report git error; nothing on GitHub yet |
| `gh pr create` fails after push | Report error; give exact retry command (branch IS pushed) |
| Any agent unavailable | Stop; do not fall back to inline editing |
| `arch-designer`/`code-implementor` edits blocked | Needs `permissionMode: acceptEdits` in frontmatter; restart session |
| Ticket needs infra | Stop; point user at the right infra repo (Rule 7) |
