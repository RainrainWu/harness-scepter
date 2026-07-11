---
name: pr-review
description: Reviews one or more GitHub pull requests in a 9fin repo via the GitHub MCP server. Asks which repo first (5 workspace repos as quick picks), lists its open PRs — prioritising ones assigned to you or where your review is requested — lets the user pick one or more via a multi-select picker (top 4 as quick picks, "Other" to type any number), then launches parallel sub-agents to review each PR simultaneously. When a blocking issue has a concrete localized fix, it drafts GitHub suggestion (```suggestion) edits in the report. After all reviews land it offers — only with explicit consent — to post COMMENT reviews back to the selected PRs carrying the conclusion plus inline suggestion comments; it never approves, requests changes, merges, or commits directly. Triggers when the user runs `/pr-review`, or asks things like "review a PR", "review my PRs", "review these PRs", "what PRs are waiting on my review", "what PRs need reviewing", "look at open PRs", "check the open PRs in a repo".
allowed-tools:
  - AskUserQuestion
  - Read
  - Agent
  - Bash(jq:*)
  - mcp__github__get_me
  - mcp__github__list_pull_requests
  - mcp__github__search_pull_requests
  - mcp__github__pull_request_read
  - mcp__github__add_issue_comment
  - mcp__github__pull_request_review_write
  - mcp__github__add_comment_to_pending_review
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 1.9.0
  category: code-review
  tags: [github, pull-request, code-review]
  mcp-server: github
---

# PR Review

Pick an open GitHub PR in a 9fin repo, review it in chat, and optionally post back. Org is always `9fin`.

## Critical rules
1. **Writes only on Step 5, with explicit consent.** Review event is always `COMMENT` — never `APPROVE`/`REQUEST_CHANGES`. Never commit, merge, edit files, or resolve threads.
2. **Sub-agent is read-only.** `quality-inspector` fetches, analyses, and returns text + optional `SUGGESTIONS` trailer. All writes on the main thread.
3. **No `python3 -c`** — use `jq` for overflow.
4. **Fixed order + pickers:** repo → list → choose → review → post. `AskUserQuestion` caps at 4 options and is mandatory at Step 5 (never plain text for the post offer).

## Steps

### 1 — Repo
Workspace repos: `chat-retrieval`, `search-infra-connector`, `document-extraction`, `aws-ssm-parameters`, `repos`. If the triggering message named a repo, use it. Otherwise `AskUserQuestion` with the five above; "Other" accepts any 9fin repo.

### 2 — List open PRs, yours first
Resolve login via `mcp__github__get_me` (fallback: `@me`). Two parallel `search_pull_requests` (`perPage: 10`) with `assignee:<login>` and `review-requested:<login>`; merge + dedupe; tag `[assigned]` / `[review]` / `[assigned+review]`. Top up via `list_pull_requests` (`perPage: 5`) — drop already-listed. Render up to 6 rows: `#<num> <title> @<author> +<add> −<del> <relative> [tag] [draft]`. Overflow via `jq` (`.items[]` for search, `.[]` for list). Zero PRs → say so and offer another repo.

### 3 — Choose
`AskUserQuestion` `multiSelect: true` (`header: "PRs"`, top 4 in priority order). <2 PRs → skip picker. Exactly 1 → confirm directly. Multiple selections reviewed in parallel.

### 4 — Delegate (parallel per PR)
Spawn one `quality-inspector` per selected PR **in parallel** (all Agent calls in one message). Brief each:
- **Coordinates:** `owner: "9fin"`, `repo`, `pullNumber`. Read-only — no GitHub writes, no working-tree changes. Return review text + optional `SUGGESTIONS` trailer.
- **Fetch parallel:** `pull_request_read` with `get`, `get_diff`, `get_files` (`perPage: 100`), `get_check_runs`. Diff too large → per-file fallback, note it.
- **Review the net three-dot diff only** (`base...head`); do not walk commits.
- **Rubrics:** always read `references/review-rubrics.md`. Classify PR type → read matching `references/type-{code-change,dependency-bump,infra-change}.md` (mixed → both, folded under headings). Read `references/suggestions.md` for inline-suggestion rules.
- **WebSearch/WebFetch** pre-approved for version research.

As each agent returns, relay its review verbatim under `### PR #<num> — <title>`. Render the human-readable suggested-changes section if a `SUGGESTIONS` trailer is present; keep the raw block out of chat.

### 5 — Offer to post
Read `references/review-summary.md` for the conclusion body spec (heading, suggestion recap, mandatory 🟢/🟡/🔴 verdict as the last line) and the 5a (no suggestions) / 5b (suggestions present) posting flows.

Multiple PRs: `AskUserQuestion` `multiSelect: true` (`header: "Post"`) listing each PR + *Don't post any*. Execute 5a or 5b per selection sequentially; confirm each URL as it lands.

## Failure modes
- GitHub MCP auth / 403 SAML → report verbatim; user runs `/mcp` or authorises PAT for `9fin` SSO.
- `quality-inspector` unavailable → review inline with same MCP methods and rubrics; still produce `SUGGESTIONS` block.
- Pending review dangling → tell user to submit/discard in GitHub UI; don't auto-delete.
- Post fails → report verbatim; review + suggestions remain in chat for manual paste.
