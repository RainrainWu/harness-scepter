---
name: pr-create
description: Turn a Linear ticket into a DRAFT GitHub PR in a 9fin repo. Reads the ticket as the spec, asks which repo, plans the change for you to approve, delegates the implementation to the strongest implementer subagent (`arch-designer`) working in an isolated git worktree on a Linear-named branch (commits via commitizen `cz`), then — only after you approve again — pushes the branch and opens a draft PR. If the ticket links a Sentry issue, pulls its error + root-cause context first so the PR is a real fix. Org is always 9fin. Triggers when the user runs `/pr-create`, or asks things like "open a PR for DOCS-904", "implement this ticket and raise a PR", "fix the Sentry issue on that ticket and draft a PR", or "turn this Linear ticket into a pull request".
allowed-tools:
  - AskUserQuestion
  - Agent
  - Read
  - Grep
  - Glob
  - mcp__linear__get_issue
  - mcp__linear__list_comments
  - mcp__linear__list_issues
  - mcp__linear__get_team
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
  version: 1.1.0
  category: developer-workflow
  tags: [linear, github, sentry, pull-request, draft-pr, worktree, commitizen, arch-designer]
  mcp-server: linear
---

# PR Create

Take a Linear ticket, implement it on a fresh branch in an **isolated git worktree**, and open a **draft** GitHub PR. Org is always **`9fin`**. The implementation is done by a subagent so the diff stays out of main context; the main thread only orchestrates, gates, and does the two outward writes (push + open draft PR).

## Critical rules

1. **Two write boundaries, both gated, both at the end.** The only outward actions are (a) `git push` of the branch and (b) opening the PR — and they happen **only** after the user approves at **Gate 2**. Nothing leaves the local machine before that. The PR is **always** created as a **draft** (`gh pr create --draft`); never open a ready-for-review PR, never merge, never push to an existing shared branch other than the ticket's own.
2. **The main thread never edits files.** All code changes are made by the **`arch-designer` worktree implementer** (Step 6) — the strongest implementer subagent, running with `isolation: "worktree"` and committing via commitizen (`cz`). The main thread reads the ticket (and any linked Sentry issue), runs the planner, gates, then pushes + opens the draft PR. If the implementer can't be spawned, stop and tell the user — do not fall back to editing inline.
3. **Plan before code.** The planner runs read-only and its plan must be approved at **Gate 1** before the implementer is spawned. No code is written on an unapproved plan.
4. **Order is fixed:** ticket → repo → read ticket (+ any linked Sentry issue) → plan → **[Gate 1]** → implement in worktree (`arch-designer`) → **[Gate 2]** → push + draft PR. Don't reorder or skip a gate.
5. **Branch name comes from Linear.** Use the `branchName` returned by `get_issue` verbatim. Only if it's empty, derive `<TEAM-KEY>-<number>-<kebab-title>` (the pattern every 9fin repo already uses). Base branch is the repo's **default branch**, freshly fetched — never branch off whatever happens to be checked out.
6. **Linear access is read-only here.** Don't change the ticket's status, assignee, or post comments to it — that's out of scope for this skill even if it would be convenient. Reading the issue + its comments is all this skill does on Linear.
7. **Sentry is read-only context, never a write target.** If the ticket links a Sentry issue, fetch it to understand the error and root cause so the PR actually fixes the fault — but never resolve, assign, or otherwise mutate the Sentry issue from this skill (no `update_issue`). Same read-only posture as Linear.

## Workspace repos (quick picks)

Offer these as quick picks in Step 2; accept any other `9fin` repo the user types. Owner is always `9fin`.

- `chat-retrieval` — 9fin AI Chat (chat + retrieval + common)
- `search-infra-connector` — ECS ingestion into Elasticsearch
- `document-extraction` — OCR / layout / table extraction pipeline
- `aws-ssm-parameters` — Terraform for Platform-V2 SSM parameters
- `repos` — Terraform "repo of repos"

Local clones live at `/Users/rainwu/Repositories/9fin/<repo>`.

## Steps

### 1 — Ticket

If the triggering message named a ticket (a Linear identifier like `DOCS-904` / `CHAT-147`, or a Linear issue URL), use it. Otherwise ask the user — in plain chat — for the ticket identifier and stop until they give one. (Don't use `AskUserQuestion` here; there's no fixed option set to offer.)

### 2 — Repo

If the triggering message named a `9fin` repo, use it. Otherwise `AskUserQuestion` with the five repos above (label = name, description = one-liner); the auto-added **"Other"** accepts any other `9fin` repo. Confirm the local clone exists at `/Users/rainwu/Repositories/9fin/<repo>` before continuing.

### 3 — Read the ticket (the spec)

Main thread, read-only:

- `mcp__linear__get_issue` with `id: "<identifier>"`, `includeRelations: true` → title, description, state, assignee, priority, `branchName`, parent, blocks/blocked-by, related/duplicate links.
- `mcp__linear__list_comments` for the issue → design notes / acceptance criteria that live in comments.

Render a short, scannable ticket summary to the user (identifier, title, the gist of the description + key acceptance criteria, any blockers). Capture the **branch name**: use `branchName` from `get_issue`; if empty, derive `<TEAM-KEY>-<number>-<kebab-title>`.

**Linked Sentry issue?** Scan the ticket's attachments/links, description, and comments for a Sentry reference (a `sentry.io` URL, or a `…/issues/<id>` link). If one is present, this is a bug-fix ticket — pull the error context so the implementer fixes the actual fault, not just the prose:

- `mcp__sentry__get_sentry_resource` on the URL/ID (or `mcp__sentry__search_issues`) → title, culprit, level, last-seen, event count, the stack trace / breadcrumbs.
- Optionally `mcp__sentry__analyze_issue_with_seer` for a root-cause hypothesis + likely fix location, and `mcp__sentry__search_issue_events` for a representative event.

Summarise the Sentry findings (error + suspected root cause) for the user alongside the ticket, and **carry this context forward** into Step 4 and Step 6. If no Sentry link is present, skip this entirely and proceed normally.

- **Identifier not found / Linear MCP error** → report verbatim, re-ask for the identifier (Step 1). Don't guess at the ticket contents.
- **Ticket is blocked by an open issue** → surface it; ask whether to proceed anyway before planning.
- **Sentry link present but Sentry MCP errors / not authenticated** → note it, fall back to the Linear spec alone, and flag in the eventual PR body that the Sentry root-cause couldn't be pulled. Don't block the whole run on Sentry.

### 4 — Plan (delegated, read-only)

Spawn the **`Plan`** agent (`subagent_type: "Plan"`, foreground) with:

- The repo path (`/Users/rainwu/Repositories/9fin/<repo>`) and a one-line note to read its `CLAUDE.md` / `README.md` first.
- The full ticket context from Step 3 (title, description, acceptance criteria, comments) as the spec to design against.
- **Any Sentry error + root-cause context from Step 3** — the plan should target the actual fault (the failing call site / bad input / unhandled case), not just restate the ticket.
- A request for: a step-by-step implementation plan, the **critical files** to touch, the test/lint entrypoints (`make test` / `make lint` / `uv run …`), and any risks or open questions.

Relay the returned plan to the user (lightly formatted is fine; don't re-architect it).

### 5 — Gate 1: approve the plan

`AskUserQuestion`, `header: "Plan"`, `multiSelect: false`:

- **Approve — implement this** → go to Step 6.
- **Revise** → capture the user's feedback and re-run Step 4 with it folded in. Loop until approved.
- **Cancel** → stop. Nothing has been changed.

### 6 — Implement (worktree subagent)

Spawn the **`arch-designer`** agent (`subagent_type: "arch-designer"`) with `isolation: "worktree"` (foreground unless the user asked to background it) — it's the strongest implementer subagent and already reads each repo's `CLAUDE.md` and respects its architectural boundaries. For an unusually large or cross-cutting ticket you may pass `model: "opus"` to the Agent call. The prompt must:

- Point it at **`/Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/pr-create/references/implementer-brief.md`** and tell it to follow that brief exactly — it is **implementing and committing the approved plan**, not just producing an architectural assessment.
- Pass the **repo**, the **branch name** (from Step 3), the **approved plan + critical files** (from Step 4/5), the **full ticket context**, and **any Sentry error + root-cause context from Step 3**.
- State the hard rule: implement the plan, run the repo's checks, **commit with commitizen (`cz`), do NOT push**, and return the exact contract from the brief (branch name, diffstat, files changed, lint/test result, proposed PR title + body, and any blockers).

Relay the implementer's returned summary to the user. **Do not** dump the full diff into chat — the diffstat + file list + test result is enough.

- If the implementer reports it is **blocked** (missing info, plan no longer viable, failing tests it can't resolve), surface that verbatim and stop — no PR. Offer to re-plan (Step 4) with the new information.

### 7 — Gate 2: push + open the draft PR

`AskUserQuestion`, `header: "Open PR"`, `multiSelect: false`:

- **Push + open draft PR** → go to Step 8.
- **Hold — don't push yet** → stop; the branch + commits stay local in the worktree. Tell the user the branch name so they can push manually later.
- **Discard** → stop; note the work lives on the local branch and can be deleted with `git branch -D <branch>` if unwanted.

### 8 — Push and create the draft PR (only after Gate 2 = yes)

From the repo clone (`/Users/rainwu/Repositories/9fin/<repo>`):

1. Resolve the default branch: `gh repo view 9fin/<repo> --json defaultBranchRef -q .defaultBranchRef.name` (fallback: `git symbolic-ref --short refs/remotes/origin/HEAD`).
2. Push: `git push -u origin <branch>` (worktrees share the repo's ref store, so the implementer's branch is visible here).
3. Open the draft PR with the title + body the implementer proposed:
   ```
   gh pr create --repo 9fin/<repo> --draft --base <default-branch> --head <branch> \
     --title "<proposed title>" --body "<proposed body>"
   ```
   The body must include the Linear identifier and issue URL so Linear auto-links the PR (e.g. a `Linear: DOCS-904` line and the URL), and — when the ticket linked a Sentry issue — a `Sentry: <issue URL>` line plus a one-line root-cause note. Honor `.github/PULL_REQUEST_TEMPLATE.md` if the implementer's body was built from it.
4. Confirm back to the user: the **PR URL** and that it was created **as a draft**.

## Failure modes

- **`gh` not authenticated** (`gh auth status` fails) → tell the user to run `gh auth login` themselves (suggest the `! gh auth login` prefix so output lands in-session). Don't fabricate a PR URL.
- **GitHub SAML / 403 for `9fin`** → report verbatim; the PAT/`gh` token needs `9fin` SSO authorization. The branch is already pushed (if Step 8.2 succeeded), so give the manual `gh pr create` command.
- **Branch already exists on origin** → it's likely someone (or a prior run) started this ticket. Don't force-push. Surface it, show `gh pr view <branch>` if a PR already exists, and ask whether to continue on the existing branch or stop.
- **Implementer's branch not visible to the main clone for push** → standard git worktrees share refs, so this is rare; if it happens, the implementer's return includes its worktree path — push from there, or re-spawn the implementer (its worktree persists once it has commits) to run the gated `git push` itself.
- **Push fails but PR step not reached** → report the git error verbatim; nothing is on GitHub yet.
- **`gh pr create` fails after a successful push** → report the error; the branch IS pushed, so give the exact `gh pr create --draft …` command for the user to retry or run via the GitHub UI.
- **Plan agent or `arch-designer` agent unavailable** → stop and tell the user; per Critical Rule 2 the main thread does not implement inline.
- **`arch-designer` can't write files in the worktree** (edits silently blocked) → it's the sub-agent permission-mode gotcha: a custom sub-agent needs `permissionMode: acceptEdits` in its frontmatter (already set on `claude-workspace/.claude/agents/arch-designer.md`), and the session must have picked it up. If it was just added, the session has to be restarted for it to take effect.
- **`get_issue` overflow / huge description** → summarize for the user but pass the full text to the Plan + implementer agents (they need the detail).
