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
  version: 2.0.0
  category: developer-workflow
  tags: [linear, github, sentry, pull-request, draft-pr, worktree, conventional-commits, arch-designer]
  mcp-server: linear
---

# PR Create

Take a Linear ticket, implement it on a fresh branch in an **isolated git worktree**, and open a **draft** GitHub PR. Org is always **`9fin`**. A subagent does the implementation so the diff stays out of main context; the main thread orchestrates, shows the diff for review, makes the commit, and does the two gated outward writes (push + open draft PR).

## Critical rules

1. **Two outward writes, one gate, at the very end.** The only actions that leave this machine are (a) `git push` and (b) opening the PR — both happen **only** after the user approves at the **PR gate** (Step 6). Nothing is pushed before that. The PR is **always** a **draft** (`gh pr create --draft`): never open it ready-for-review, never merge, never push to a shared branch other than the ticket's own.
2. **The main thread never edits files.** All code changes are made by the **`arch-designer` worktree implementer** (Step 5) — the strongest implementer subagent, working in an **isolated git worktree it creates itself** inside the target repo (the workspace root isn't a git repo, so the harness `isolation: "worktree"` mode can't be used). It **stages** the change and proposes a Conventional Commits message but **does not commit** — the commit is made only after the diff review. If it can't be spawned, stop and tell the user; never fall back to editing inline.
3. **Plan before code, but implement without an approval gate.** The planner (Step 4) runs read-only and its plan is shown to the user for visibility — then implementation proceeds **directly**. The user's decision point is **reviewing the actual diff** once it exists (Step 5/6); they then commit and choose whether to open the draft PR (or refine). No separate "approve the plan" gate.
4. **Order is fixed:** pick ticket → repo → read ticket (+ any linked Sentry issue) → plan (read-only) → implement in worktree, staged but **uncommitted** (`arch-designer`) → **[review diff + gate]** → **commit** → push + draft PR. Don't reorder or skip the gate.
5. **Branch name pattern is `IDENTIFIER-brief-name`.** Derive it as the issue identifier + a 2–4-word kebab summary of the title — e.g. `DOCS-957-lint-data-models`, `CHAT-147-fix-stream-timeout`. (This trims Linear's verbose `gitBranchName`, which carries a `rainwu/` prefix and the full title.) Base branch is the repo's **default branch**, freshly fetched — never branch off whatever is checked out. **Clean start:** before creating it, the implementer deletes any leftover worktree + **local** branch sharing this ticket's identifier prefix (e.g. `DOCS-957*`) from a prior/discarded run; remote (`origin`) branches are never deleted.
6. **Linear is read-only here.** Don't change the ticket's status, assignee, or comments — reading the issue + its comments is all this skill touches on Linear.
7. **Sentry is read-only context, never a write target.** If the ticket links a Sentry issue, fetch it to understand the error + root cause so the PR fixes the real fault — but never resolve, assign, or mutate it (no `update_issue`).
8. **Code changes only — no infra, no cloud resources.** Scope is **application/source code** plus the tests, docstrings, and in-repo config that ship with it. Never plan or implement infrastructure-as-code (`terraform/`, `*.tf`, `*.tfvars`, CloudFormation, Helm/k8s manifests, infra-provisioning Dockerfile/CI) or the creation/modification/deletion of any **cloud resource** (SSM, ECS, Lambda, Step Functions, SQS/SNS, S3, IAM, Elasticsearch indices/templates/ILM, secrets, DNS, etc.). If the ticket fundamentally needs an infra or cloud-resource change (including any ticket in the Terraform-only repos `aws-ssm-parameters` / `repos`), this skill is **out of scope** — stop and tell the user. No AWS/cloud API calls are ever made by this skill.
9. **Commits are plain Conventional Commits, made after the diff review.** The commit is made only **after the user reviews the diff** (Step 6), using `git -c commit.gpgsign=false commit -m "<msg>"` (per-command override — never modify the config file). Message format: `<type>: <TICKET-ID> <summary>` (Conventional Commits). **No commitizen** (`cz`) and **no `-S`** flag.

## Workspace repos (quick picks)

Offer these in Step 2; accept any other `9fin` repo the user types. Owner is always `9fin`. Local clones live at `/Users/rainwu/Repositories/9fin/<repo>`.

- `chat-retrieval` — 9fin AI Chat (chat + retrieval + common)
- `search-infra-connector` — ECS ingestion into Elasticsearch
- `document-extraction` — OCR / layout / table extraction pipeline
- `aws-ssm-parameters` — Terraform for Platform-V2 SSM parameters (infra-only)
- `repos` — Terraform "repo of repos" (infra-only)

## Steps

### 1 — Pick the ticket

**If the triggering message named a ticket** (a Linear identifier like `DOCS-904` / `CHAT-147`, or a Linear issue URL), use it directly and skip the picker.

**Otherwise, surface the user's current-cycle work to choose from:**

Spawn the **`secretary`** agent (`subagent_type: "secretary"`, foreground) with: resolve the **Retrieval** team, fetch its current cycle, and list all open issues assigned to `rain@9fin.com` in that cycle — returning each issue's identifier, title, state, and a one-word nature tag (feature / bug / infra). Exclude **Done** issues.

Using the returned list:
- Prefer open, code-eligible ones as quick picks (skip obvious infra/ops/planning tickets per Critical Rule 8, but they may still be typed in via "Other").
- `AskUserQuestion`, `header: "Ticket"`, `multiSelect: false` — up to four issues as arrow-key quick picks (label = identifier, description = title + status + nature). The auto-added **"Other"** lets the user type any identifier. List the remaining open issues in your preamble so "Other" is a real fallback.

### 2 — Repo

Resolve the repo in this priority order — stop at the first match, never ask if avoidable:

1. **Triggering message** named a `9fin` repo → use it.
2. **Ticket description** contains a repo name — fetch the ticket (`mcp__linear__get_issue`) if not already done and scan the description for a `#### Repository` section or any line that names a 9fin repo. Use the named repo directly.
3. **Neither** → `AskUserQuestion` with the repos above (label = name, description = one-liner); **"Other"** accepts any other `9fin` repo.

Confirm the local clone exists at `/Users/rainwu/Repositories/9fin/<repo>` before continuing.

### 3 — Read the ticket (the spec)

Main thread, read-only:

- `mcp__linear__get_issue` with `id: "<identifier>"`, `includeRelations: true` → title, description, state, assignee, priority, parent, blocks/blocked-by, related/duplicate links.
- `mcp__linear__list_comments` → design notes / acceptance criteria that live in comments.

Render a short, scannable summary (identifier, title, description gist + key acceptance criteria, any blockers). Derive the **branch name** per Critical Rule 5 (`IDENTIFIER-brief-name`).

**Linked Sentry issue?** Scan the ticket's attachments/links, description, and comments for a Sentry reference (a `sentry.io` URL or a `…/issues/<id>` link). If present, this is a bug-fix ticket — pull the error context so the implementer fixes the actual fault:

- `mcp__sentry__get_sentry_resource` on the URL/ID (or `search_issues`) → title, culprit, level, last-seen, event count, stack trace / breadcrumbs.
- Optionally `analyze_issue_with_seer` for a root-cause hypothesis + likely fix location, and `search_issue_events` for a representative event.

Summarise the Sentry findings alongside the ticket and **carry them into Steps 4 and 5**. No Sentry link → skip this entirely.

Edge cases:

- **Identifier not found / Linear MCP error** → report verbatim, re-pick the ticket (Step 1). Don't guess at contents.
- **Ticket blocked by an open issue** → surface it; ask whether to proceed before planning.
- **Sentry link present but Sentry MCP errors / unauthenticated** → note it, fall back to the Linear spec alone, and flag in the PR body that the root-cause couldn't be pulled. Don't block the run on Sentry.

### 4 — Plan (delegated, read-only — no gate)

Spawn the **`arch-designer`** agent (`subagent_type: "arch-designer"`, foreground, **planning mode — read-only, do not write or edit any files**) with:

- The repo path (`/Users/rainwu/Repositories/9fin/<repo>`) and a note to read its `CLAUDE.md` / `README.md` first.
- The full ticket context from Step 3 (title, description, acceptance criteria, comments) as the spec.
- **Any Sentry error + root-cause context** — target the actual fault (failing call site / bad input / unhandled case), not just the prose.
- A request for: a step-by-step plan, the **critical files** to touch, the **Makefile targets** to run for verification (`make test` / `make lint` / `make pre-commit` — never raw `uv run` / `poetry run`), and any risks or open questions.
- **The code-only constraint (Critical Rule 8):** code, tests, and in-repo config only — no IaC, no cloud-resource changes. If the ticket can't be satisfied without infra, the planner must say so explicitly instead of producing a code plan.
- **Explicit read-only instruction:** produce the plan only — **do not write, create, or modify any files** in this step. File edits happen in Step 5 only.

Relay the plan to the user for visibility (light formatting; don't re-architect it), then **proceed straight to Step 5** — there is no approve-the-plan gate. **Exception:** if the plan reports the ticket needs infra / cloud-resource changes, **stop** and tell the user this skill is code-only and out of scope (Critical Rule 8) — don't implement.

### 5 — Implement (worktree subagent)

Spawn the **`arch-designer`** agent (`subagent_type: "arch-designer"`, foreground unless told to background it) — it reads each repo's `CLAUDE.md` and respects its architectural boundaries. **Do not pass `isolation: "worktree"`** — the workspace root isn't a git repo so the harness can't create one; the brief tells the implementer to create its own worktree (under `/Users/rainwu/Repositories/9fin/.pr-create-worktrees/<branch>`) and clean up any legacy same-prefix branch first. For an unusually large/cross-cutting ticket you may pass `model: "opus"`. The prompt must:

- Point it at **`/Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/pr-create/references/implementer-brief.md`** and tell it to follow that brief exactly — it is **implementing and staging the plan (it does NOT commit)**, not producing an architectural assessment.
- Pass the **repo**, the **branch name** (Step 3), the **plan + critical files** (Step 4), the **full ticket context**, and **any Sentry root-cause context** (Step 3).
- State the hard rule: implement the plan, run the repo's checks **via the Makefile targets** (`make test` / `make lint` / `make pre-commit` — not raw `uv run`), **stage the change deliberately and propose a Conventional Commits message, but do NOT commit, push, or open a PR**, and return the brief's contract (branch name, worktree path, staged files, diffstat, lint/test result, proposed commit message + PR title/body, blockers).
- **Restate Critical Rule 8:** code, tests, in-repo config only — no IaC, no cloud-resource changes. If implementing turns out to require an infra change, it must **stop and report as blocked**, not improvise one.

Relay the implementer's returned summary (staged files + diffstat + test result), **then show the meaningful code diff** so the user can review the actual changes *before the commit*. Read it from the worktree the implementer reported — `git -C <worktree> diff "origin/<default>"..HEAD -- <meaningful paths>` (the change is staged-but-uncommitted, so diff against the base branch) — and render the real diff for source/code files. **Exclude auto-generated files**: lock files (`uv.lock`, `poetry.lock`, `package-lock.json`, …), generated specs/snapshots, and other machine-generated artifacts — for those just note in one line that they changed, don't paste them. If the diff is very large, show the most meaningful files in full and summarise the rest. If it reports **blocked** (missing info, plan no longer viable, unresolvable test failures), surface that verbatim and stop — nothing committed. Offer to re-plan (Step 4) with the new information.

**Present the changed-files summary as a markdown table** (before the per-file diffs), one row per file. Parse the `git diff --stat` output to produce columns: `File`, `Status` (Added / Modified / Deleted / Renamed), `+Added`, `-Removed`. Auto-generated files that are excluded from the diff still get a row — mark them `(auto-generated, not shown)` in the Status column with no line counts. Example shape:

| File | Status | +Added | -Removed |
|------|--------|--------|----------|
| `src/foo.py` | Modified | 15 | 5 |
| `src/bar.py` | Modified | 0 | 3 |
| `uv.lock` | (auto-generated, not shown) | — | — |

### 6 — Gate: review the diff, then commit and decide on the PR

The meaningful diff is now shown (Step 5) and **nothing is committed yet**. `AskUserQuestion`, `header: "Commit"`, `multiSelect: false`:

- **Commit + open draft PR** → Step 7: make the commit, then push + open the draft PR.
- **Commit, don't push** → Step 7 makes the commit only, then stop; give the branch name to push later.
- **Refine** → capture feedback and re-run Step 5 (or Step 4 first if the plan itself needs rework). Nothing committed or pushed. Loop back here.
- **Discard** → stop; nothing committed. The staged work lives in the worktree (`git -C <repo> worktree remove --force <worktree>` + `git -C <repo> branch -D <branch>` to drop it).

### 7 — Commit, then push and create the draft PR

Work from the worktree the implementer reported (its branch is visible to the main clone too — worktrees share the ref store).

1. **Make the commit** with the implementer's Conventional Commits message — the change is already staged (Critical Rule 9):
   ```
   git -C <worktree> -c commit.gpgsign=false commit -m "<proposed commit message>"
   ```
   The `-c commit.gpgsign=false` flag is a per-command override — it bypasses the global GPG signing setting without modifying any config file. Do not use `-S` and do not use `cz`.
2. **If the gate chose "don't push"**, stop here and report the branch name. Otherwise continue.
3. Resolve the default branch: `gh repo view 9fin/<repo> --json defaultBranchRef -q .defaultBranchRef.name` (fallback: `git symbolic-ref --short refs/remotes/origin/HEAD`).
4. Push: `git push -u origin <branch>`.
5. Open the draft PR with the implementer's proposed title + body. **Title pattern:** `<TICKET-ID>: <Brief Description>` (e.g. `DOCS-957: Strictly Lint Data Models`).
   ```
   gh pr create --repo 9fin/<repo> --draft --base <default-branch> --head <branch> \
     --assignee rainwu \
     --title "<proposed title>" --body "<proposed body>"
   ```
   The body opens with a `> 🤖 This PR was created by Rain's Claude agent.` attribution line, then a **Summary** section and a **References** section. The Summary should be 2–4 bullets capturing the *direction and intention* of the change — what problem it solves and why — not a file-by-file or API-level description. Avoid phrases like "change X to Y in file Z"; prefer "enable strict type checking on domain models" or "fix incorrect return type that was masking a real bug". Then a **References** section with the Linear issue link (its `<TICKET-ID>` lets Linear auto-link the PR) plus the Sentry issue link when one was linked. Honor `.github/PULL_REQUEST_TEMPLATE.md` if present, but still include the agent-attribution line and the Linear link.
6. **Remove the worktree** (but keep the local branch so it can be checked out for further fixes):
   ```
   git -C <repo> worktree remove <worktree-path>
   ```
   Do NOT delete the local branch after a successful push — only delete it on "Discard" (Step 6).
7. Confirm back: the **PR URL**, that it was created **as a draft**, and that the branch `<branch>` is available locally in `<repo>` for further work.

## Failure modes

- **`gh` not authenticated** (`gh auth status` fails) → tell the user to run it themselves (suggest `! gh auth login` so output lands in-session). Don't fabricate a PR URL.
- **GitHub SAML / 403 for `9fin`** → report verbatim; the token needs `9fin` SSO authorization. The branch is already pushed (if push succeeded), so give the manual `gh pr create` command.
- **Branch already exists on origin** → likely a prior run or teammate started this ticket. Don't force-push. Surface it, show `gh pr view <branch>` if a PR exists, and ask whether to continue on it or stop.
- **Implementer's branch not visible for push** → git worktrees share refs, so this is rare; if it happens, push from the worktree path in the implementer's return, or re-spawn it to run the gated `git push` itself.
- **`git commit` fails** (e.g. a pre-commit/commit-msg hook rejects the message) → report the error verbatim. If a hook enforces a stricter message format, fix `<msg>` to satisfy it and retry. The `-c commit.gpgsign=false` flag already handles GPG signing globally — if signing still fails for another reason, surface the error and let the user commit themselves. The change is already staged, so nothing is lost.
- **Push fails before the PR step** → report the git error verbatim; nothing is on GitHub yet.
- **`gh pr create` fails after a successful push** → report the error; the branch IS pushed, so give the exact `gh pr create --draft …` command to retry.
- **`secretary` agent unavailable** → stop and tell the user; the Linear issue picker can't be populated without it.
- **`arch-designer` agent unavailable** → stop and tell the user; per Critical Rule 2 the main thread does not implement inline.
- **`arch-designer` can't write files in the worktree** (edits silently blocked) → the sub-agent permission-mode gotcha: a custom sub-agent needs `permissionMode: acceptEdits` in its frontmatter (already set on `claude-workspace/.claude/agents/arch-designer.md`); if just added, restart the session for it to take effect.
- **`get_issue` overflow / huge description** → summarize for the user but pass the full text to the `arch-designer` planner and implementer (they need the detail).
- **Ticket needs infra / cloud-resource changes** → if the plan (Step 4) or implementer (Step 5) finds code alone can't satisfy it (needs Terraform/IaC or a cloud-resource change), **stop** (Critical Rule 8). Point the user at the right infra repo + its apply pipeline; don't smuggle infra into a PR.
- **Repo is infra-only (`aws-ssm-parameters` / `repos`)** → Terraform-only; a code-only PR there is rarely meaningful. If picked in Step 2, flag that the skill won't make infra changes and confirm there's a genuine code change before planning.
