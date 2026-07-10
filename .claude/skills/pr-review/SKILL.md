---
name: pr-review
description: Reviews one or more GitHub pull requests in a 9fin repo via the GitHub MCP server. Asks which repo first (5 workspace repos as quick picks), lists its open PRs — prioritising ones assigned to you or where your review is requested — lets the user pick one or more via a multi-select picker (top 4 as quick picks, "Other" to type any number), then launches parallel sub-agents to review each PR simultaneously. When a blocking issue has a concrete localized fix, it drafts GitHub suggestion (```suggestion) edits in the report. After all reviews land it offers — only with explicit consent — to post COMMENT reviews back to the selected PRs carrying the conclusion plus inline suggestion comments; it never approves, requests changes, merges, or commits directly. Triggers when the user runs `/pr-review`, or asks things like "review a PR", "review my PRs", "review these PRs", "what PRs are waiting on my review", "what PRs need reviewing", "look at open PRs", "check the open PRs in a repo".
allowed-tools:
  - AskUserQuestion
  - Read
  - Grep
  - Glob
  - WebSearch
  - WebFetch
  - Agent
  - Bash(jq:*)
  - mcp__github__get_me
  - mcp__github__list_pull_requests
  - mcp__github__search_pull_requests
  - mcp__github__pull_request_read
  - mcp__github__search_code
  - mcp__github__get_file_contents
  - mcp__github__list_tags
  - mcp__github__get_tag
  - mcp__github__list_releases
  - mcp__github__add_issue_comment
  - mcp__github__pull_request_review_write
  - mcp__github__add_comment_to_pending_review
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 1.8.0
  category: code-review
  tags: [github, pull-request, code-review]
  mcp-server: github
---

# PR Review

Pick an open GitHub PR in a 9fin repo, review it in chat, and optionally post back. Org is always `9fin`.

## Critical rules

1. **Writes only on the Step 5 post path, with explicit consent.** Review event is always `COMMENT` — never `APPROVE`/`REQUEST_CHANGES`. Never commit, merge, edit files, or resolve threads.
2. **Subagent is strictly read-only.** `quality-inspector` fetches, analyses, and returns text + `SUGGESTIONS` block only. All writes happen in Step 5 on the main thread.
3. **No Python parsing** — use `jq` for overflow; never `python3 -c`.
4. **Fixed order:** repo → list → choose → review → offer to post. `AskUserQuestion` caps at 4 options.
5. **Always `AskUserQuestion` at Step 5** — never plain text for the post offer.

## Workspace repos: `chat-retrieval`, `search-infra-connector`, `document-extraction`, `aws-ssm-parameters`, `repos`

## Steps

### 1 — Repo
If the triggering message named a repo, use it. Otherwise `AskUserQuestion` with the five repos above; "Other" accepts any 9fin repo.

### 2 — List open PRs, yours first
Resolve login via `mcp__github__get_me` (fallback: `@me`). Run two parallel `search_pull_requests` queries (`perPage: 10`): `assignee:<login>` and `review-requested:<login>`. Merge + de-dupe; tag `[assigned]`, `[review]`, or `[assigned+review]`. Top up with `list_pull_requests` (`perPage: 5`, Tier 2) — drop any already in Tier 1. Render up to 6 rows: `#<num> <title> @<author> +<add> −<del> <relative> [tag] [draft]`. Overflow → `jq` (`.items[]` for search, `.[]` for list). Zero PRs → say so, offer another repo.

### 3 — Choose
`AskUserQuestion` with `multiSelect: true` (`header: "PRs"`, top 4 in priority order, auto-added "Other"). Fewer than 2 PRs → skip picker. Exactly 1 → confirm directly. Multiple selections allowed — each selected PR will be reviewed in parallel.

### 4 — Delegate fetch + review (parallel per PR)
For **each** selected PR, spawn a `quality-inspector` sub-agent **in parallel** (all Agent calls in one message). Each agent receives:
- **Coordinates:** `owner: "9fin"`, `repo`, `pullNumber` for its PR.
- **Read-only:** no GitHub writes, no working-tree changes. Return review text + `SUGGESTIONS` trailer only.
- **Fetch in parallel:** `pull_request_read` with `method: "get"`, `"get_diff"`, `"get_files"` (`perPage: 100`), `"get_check_runs"`. If diff too large, degrade to per-file and note it.
- **Review the net diff only** (`base...head` three-dot diff). Do not walk individual commits.
- **Rubrics:** read `references/review-rubrics.md` (Step 0 + severity rules, always). Classify PR type and read the matching file:
  - **Type 1** (general code) → `references/type-1.md`
  - **Type 2** (renovate/dependabot author, or diff only touches manifests/lockfiles) → `references/type-2.md`
  - **Type 3** (touches `terraform/` or `.github/workflows/`, not a pure dep bump) → `references/type-3.md`
  Mixed PR → read both relevant type files; fold under clear headings. Read `references/suggestions.md` for inline suggestion rules.
- **WebSearch/WebFetch** pre-approved for version research and known-issues lookups.
- **`SUGGESTIONS` trailer:** machine-readable block at the end of the message (see `suggestions.md`); omit if no line-local suggestions.

As each agent completes, relay its review **verbatim** under a `### PR #<num> — <title>` heading. If a `SUGGESTIONS` block is present, render the human-readable suggested-changes section and note how many inline suggestions are ready; keep the raw `SUGGESTIONS` block out of chat output. After all agents finish, move to Step 5.

### 5 — Offer to post
**Conclusion body** heading: `## Review by Rain's Claude Agent`. No duplication between body and inline comments — if a finding has a suggestion (posted inline in 5b), the body only points to it in one line; full explanation lives on the inline comment. Close body with `Left N inline \`\`\`suggestion\` edits on the blocking items.`

**Single PR reviewed:** behave exactly as below (5a/5b).

**Multiple PRs reviewed:** `AskUserQuestion` with `multiSelect: true` (`header: "Post"`) listing each PR as an option (`Post review for #<num> <title>`), plus a *Don't post any* option. For each selected PR, execute the 5a or 5b path (depending on whether it has suggestions). Post sequentially — confirm each URL as it completes.

**5a — No `SUGGESTIONS` block:** `AskUserQuestion` (`header: "Post"`): *Post conclusion comment* or *Don't post*. If post: `add_issue_comment` (`owner: "9fin"`, `repo`, `issue_number`, `body`). Confirm URL.

**5b — `SUGGESTIONS` block present:** `AskUserQuestion` (`header: "Post"`): *Post review + N inline suggestions*, *Post conclusion comment only*, or *Don't post*. For option 1:
1. `pull_request_review_write` `method: "create"` — omit `event` (stays pending, no body).
2. `add_comment_to_pending_review` per record: `path`, `line`, `side: "RIGHT"`, `subjectType: "LINE"`; `startLine`/`startSide` only when `start_line` present. Body: rationale line + fenced ` ```suggestion ` block. On `422` → skip that suggestion, continue, list skipped ones after.
3. `pull_request_review_write` `method: "submit_pending"` `event: "COMMENT"` with conclusion body. Confirm URL + how many suggestions landed.

If `create` fails → offer 5a fallback. If `submit_pending` fails → tell user a pending review is left on the PR.

## Failure modes
- **GitHub MCP auth error / 403 SAML** → report verbatim, tell user to run `/mcp` or authorise PAT for `9fin` SSO.
- **`quality-inspector` unavailable** → review inline with same MCP methods and rubrics; still produce `SUGGESTIONS` block.
- **Pending review dangling** → tell user to submit or discard in GitHub UI; don't auto-delete.
- **Post fails** → report verbatim; review + suggestions remain in chat for manual paste.
