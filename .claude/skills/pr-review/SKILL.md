---
name: pr-review
description: Reviews one or more GitHub pull requests in a 9fin repo via the GitHub MCP server. Asks which repo first (5 workspace repos as quick picks), lists its open PRs — prioritising ones assigned to you or where your review is requested — lets the user pick one or more via a multi-select picker (top 4 as quick picks, "Other" to type any number), then launches parallel sub-agents to review each PR simultaneously. Each PR's review + post gate runs independently — no cross-PR barrier. Convenience shortcut: when `$ARGUMENTS` contains `renovate` (or the user picks "Review all N renovate PRs"), selects every PR authored by `renovate[bot]` in the repo. When a blocking issue has a concrete localized fix, it drafts GitHub suggestion (```suggestion) edits in the report. Post-back is per-PR and branches by author: **renovate PRs** let the user pick the review event (`APPROVE` / `REQUEST_CHANGES` / `COMMENT`); **non-renovate PRs** default to PENDING (draft — Rain submits on GitHub after reviewing) with an opt-in to submit as `COMMENT` immediately. It never merges or commits, and never auto-picks a review event. Triggers when the user runs `/pr-review`, or asks things like "review a PR", "review my PRs", "review these PRs", "review all renovate PRs", "what PRs are waiting on my review", "what PRs need reviewing", "look at open PRs", "check the open PRs in a repo".
allowed-tools:
  - AskUserQuestion
  - Read
  - Agent
  - Bash(jq:*)
  - Contains simple_expansion
  - Contains command_substitution
  - Contains subexpressions
  - Contains unquoted_variable_expansion
  - mcp__github__get_me
  - mcp__github__list_commits
  - mcp__github__list_pull_requests
  - mcp__github__search_pull_requests
  - mcp__github__pull_request_read
  - mcp__github__get_file_contents
  - mcp__github__search_code
  - mcp__github__pull_request_review_write
  - mcp__github__add_comment_to_pending_review
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 1.12.0
  category: code-review
  tags: [github, pull-request, code-review]
  mcp-server: github
---

# PR Review

Pick an open GitHub PR in a 9fin repo, review it in chat, and optionally post back. Org is always `9fin`.

## Critical rules
1. **Writes only on Step 5, per-PR consent.** Renovate PRs: user picks the review event (`APPROVE` / `REQUEST_CHANGES` / `COMMENT`); verdict emoji only pre-selects the recommended option. Non-renovate PRs: default posts as PENDING (Rain submits on GitHub); explicit opt-in submits as `COMMENT`. Skill never `APPROVE`s / `REQUEST_CHANGES` a non-renovate PR, and never merges, commits, or resolves threads.
2. **One thread per anchored finding.** Every Critical / Warning finding with a `path:line` anchor posts as its own inline comment via `add_comment_to_pending_review` — separate discussion threads, pinned to the code so author and reviewers can reply / resolve independently. Un-anchored findings (missing tests, general design notes, CI failures) and Approved / confirmations stay in the top-level review body. Applies to both renovate and non-renovate flows.
3. **Sub-agent is read-only.** `quality-inspector` fetches, analyses, returns text + optional `SUGGESTIONS` trailer. All writes on the main thread.
4. **No `python3 -c`** — use `jq` for overflow.
5. **Independent per PR.** Each PR runs its own review + post gate; never batch a coarse gate across PRs.

## Steps

### 1 — Repo
Workspace repos: `chat-retrieval`, `search-infra-connector`, `document-extraction`, `aws-ssm-parameters`, `repos`. If the triggering message named a repo, use it. Otherwise `AskUserQuestion` with the five above; "Other" accepts any 9fin repo.

### 2 — List open PRs, yours first
Resolve login via `mcp__github__get_me` (fallback: `@me`). Two parallel `search_pull_requests` (`perPage: 10`) with `assignee:<login>` and `review-requested:<login>`; merge + dedupe; tag `[assigned]` / `[review]` / `[assigned+review]`. Top up via `list_pull_requests` (`perPage: 5`); drop dupes. Render up to 6 rows: `#<num> <title> @<author> <relative> [tag] [draft]`. Overflow via `jq` (`.items[]` for search, `.[]` for list). Track `N_renovate` (PRs authored by `renovate[bot]`) for Step 3's convenience option. **Capture each PR's `user.login`** — Step 5 branches on it. Zero PRs → say so and offer another repo.

### 3 — Choose
`AskUserQuestion` `multiSelect: true` (`header: "PRs"`, top 4 in priority order). When `N_renovate ≥ 2`, include `Review all N renovate PRs` as one option (after specific picks — specific usually beats blanket sweeps). If `$ARGUMENTS` contains `renovate` (case-insensitive) and `N_renovate ≥ 1`, skip the picker and select all renovate PRs directly. Exactly 1 PR → confirm directly. <2 PRs → skip picker.

### 4 — Delegate (parallel per PR)
Spawn one `quality-inspector` per selected PR **in parallel** (all Agent calls in one message). Brief each: `owner: "9fin"`, `repo`, `pullNumber`; read-only; fetch `pull_request_read` methods (`get`, `get_diff`, `get_files perPage:100`, `get_check_runs`) in parallel; review the net three-dot diff only (`base...head`, no commit walk); read `references/review-rubrics.md` + the matching `type-{code-change,dependency-bump,infra-change}.md` (mixed → both, folded under headings) + `references/suggestions.md`. `WebSearch`/`WebFetch` pre-approved for version research.

**As each agent returns** (task-notification arrives): (a) relay its review verbatim under `### PR #<num> — <title>`, (b) render the human-readable suggested-changes section if a `SUGGESTIONS` trailer is present (keep the raw block out of chat), (c) immediately trigger Step 5 for THAT PR. Do NOT wait for siblings — each PR is an independent mini-pipeline.

### 5 — Offer to post (per PR, independent)
Each PR gets its own gate the moment its review lands. Branch by the `user.login` captured at Step 2.

- **`renovate[bot]`** → `AskUserQuestion` `multiSelect: false` (`header: "Event"`) with `Approve 🟢`, `Request changes 🔴`, `Comment`, `Don't post`. Mark the option matching the verdict emoji as `(Recommended)` and place it first (🟢→Approve, 🔴→Request changes, 🟡→Comment).
- **anyone else** → `AskUserQuestion` `multiSelect: false` (`header: "Post"`) with `Leave pending on GitHub (Recommended)`, `Submit as COMMENT review now`, `Don't post`.

Execute the chosen path per `references/review-summary.md`; confirm the URL as each post lands, then move to the next PR's gate as its review arrives.

## Failure modes
- GitHub MCP auth / 403 SAML → report verbatim; user runs `/mcp` or authorises PAT for `9fin` SSO.
- `quality-inspector` unavailable → review inline with same MCP methods and rubrics; still produce `SUGGESTIONS` block.
- Pending review dangling → tell user to submit/discard in GitHub UI; don't auto-delete.
- Post fails → report verbatim; review + suggestions remain in chat for manual paste.
