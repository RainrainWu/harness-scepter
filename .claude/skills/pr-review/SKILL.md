---
name: pr-review
description: Reviews a GitHub pull request in a 9fin repo via the GitHub MCP server. Asks which repo first (5 workspace repos as quick picks), lists its open PRs — prioritising ones assigned to you or where your review is requested — lets the user pick one via an arrow-key picker (top 4 as quick picks, "Other" to type any number), then renders a read-only review in chat. After the review it offers to post a single conclusion comment back to the PR — only with explicit consent. Triggers when the user runs `/pr-review`, or asks things like "review a PR", "review my PRs", "what PRs are waiting on my review", "what PRs need reviewing", "look at open PRs", "check the open PRs in a repo".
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
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 1.5.0
  category: code-review
  tags: [github, pull-request, code-review]
  mcp-server: github
---

# PR Review

Pick an open GitHub PR in a 9fin repo, produce a focused review in chat, and optionally post it back. Org is always **`9fin`**.

## Critical rules

1. **One write only, and only with consent.** The single permitted write is the optional conclusion comment in Step 6, via `mcp__github__add_issue_comment`, after the user explicitly opts in. Every other step is read-only. Never approve, request changes, submit a formal review, merge, edit files, or post inline comments — even if asked. No `*_write` / `create_*` / `merge_*` / review-submit tools.
2. **The subagent is strictly read-only.** Steps 4–5 run inside a `quality-inspector` Agent call so the diff stays out of main context. It fetches + analyses + returns review text only — no GitHub writes, no working-tree changes. The opt-in comment is posted by the *main flow*, never the subagent.
3. **No Python parsing.** If an MCP response overflows context, use `jq` (`Bash(jq:*)`) on the saved file or delegate — never `python3 -c`.
4. **Order is fixed:** repo → list → choose → review → offer to post. Always confirm the repo (Step 1) unless the user named one in the triggering message. Owner is always `9fin`.

## Workspace repos (quick picks)

Offer these as quick picks; accept any other 9fin repo the user types.

- `chat-retrieval` — 9fin AI Chat (chat + retrieval + common)
- `search-infra-connector` — ECS ingestion into Elasticsearch
- `document-extraction` — OCR / layout / table extraction pipeline
- `aws-ssm-parameters` — Terraform for Platform-V2 SSM parameters
- `repos` — Terraform "repo of repos"

## Steps

### 1 — Repo

If the triggering message named a 9fin repo, use it. Otherwise `AskUserQuestion` with the five repos above (label = name, description = one-liner); "Other" accepts any 9fin repo.

### 2 — List open PRs, yours first

First resolve the user's GitHub login: `mcp__github__get_me` → `login` (likely `rain-9fin`). If `get_me` fails, use the literal `@me` in the queries below.

Build the list in two tiers:

**Tier 1 — for you (prioritised).** Two `mcp__github__search_pull_requests` queries (run in parallel), each `perPage: 10`:
- assigned to you: `query: "repo:9fin/<chosen> is:open is:pr assignee:<login>"`
- your review requested: `query: "repo:9fin/<chosen> is:open is:pr review-requested:<login>"`

Merge + de-dupe by PR number. Tag each: `[assigned]`, `[review]`, or `[assigned+review]` if in both. These are the prioritised PRs and always lead the list.

**Tier 2 — recent (context fill).** `mcp__github__list_pull_requests` with `owner: "9fin"`, `repo: <chosen>`, `state: "open"`, `sort: "updated"`, `direction: "desc"`, `perPage: 5`. Use these only to top up the list after Tier 1 — drop any PR already shown in Tier 1.

Render one numbered list — **Tier 1 first** (most-recently-updated within the tier), then Tier 2 — up to ~6 rows:

```
1. #482  Add retry backoff   @alice    +120 −18   updated 2h ago   [review]
2. #479  Fix chunk overlap   @bob      +44  −9     updated 1d ago   [assigned]
3. #475  Bump deps           renovate  +8   −8     updated 3d ago
```

Show: number, title, author, additions/deletions if present, relative `updatedAt`, the for-you tag (`[assigned]` / `[review]` / `[assigned+review]`) when applicable, and `[draft]` when draft.

- **No for-you PRs** → say so briefly (`No PRs assigned to you or awaiting your review in 9fin/<repo> — showing the latest open PRs instead.`) and fall back to the Tier-2 list only. The skill still reviews any PR.
- **Overflow** (tool saved result to a file) → extract with `jq`; note `search_pull_requests` nests results under `.items`, e.g. `jq -r '.items[] | "\(.number)\t\(.draft)\t\(.user.login)\t\(.updated_at)\t\(.title)"' <file>` (`list_pull_requests` is a top-level array — use `.[]`). Never Python.
- **Zero open PRs at all** → say `No open PRs in 9fin/<repo>.`, offer another repo, stop.
- **404 / not found** → report verbatim, re-offer Step 1.

### 3 — Choose (arrow-key picker)

`AskUserQuestion` so the user selects with the arrow keys instead of typing a number. `AskUserQuestion` caps at **4 options**, so offer the **top 4** PRs **in priority order** — your `[assigned]` / `[review]` PRs (Tier 1) first, then the most-recent others (Tier 2) — as quick picks; the auto-added **"Other"** covers any remaining PR (numbers are visible from the Step 2 list) and any other open PR in the repo.

- One question, `header: "PR"`, `multiSelect: false`.
- One option per PR (priority order, up to 4): `label: "#<number> <title>"` (trim title to keep the label short), `description: "[<assigned/review>] · @<author> · +<add> −<del> · updated <relative> [· draft]"`. Lead the description with the for-you tag when present so the prioritised ones read clearly; omit the tag for Tier-2 PRs.
- If "Other" is chosen, the user types a PR number — accept any open PR in the repo as-is.
- Fewer than 4 PRs in the combined list → list only what exists (`AskUserQuestion` needs ≥2 options; if exactly 1 PR, skip the picker and confirm that single PR directly).

Confirm the chosen PR before fetching.

### 4 — Delegate fetch + review

Launch the **`quality-inspector`** agent (`subagent_type: "quality-inspector"`) with a prompt covering:

- **Coordinates:** `owner: "9fin"`, `repo: <chosen>`, `pullNumber: <n>`.
- **Read-only mandate (hard rule):** no GitHub writes, no working-tree changes — fetch, analyse, return review text only.
- **Fetch via `mcp__github__pull_request_read` in parallel:** `method: "get"` (metadata), `"get_diff"` (core), `"get_files"` (scope, `perPage: 100`), `"get_check_runs"` or `"get_status"` (CI). If `get_diff` is too large, degrade to per-file review via `get_files` + targeted reads and say so in the header. No Python — use `jq` / MCP pagination for oversized output.
- **Review the net diff only — latest commit vs target branch.** `get_diff` returns GitHub's cumulative `base...head` (three-dot) diff: the net change the PR's head commit introduces relative to the base/target branch, **regardless of how many commits are on the branch**. Review *that* and only that. Do **not** walk the PR's individual commits, diff commit-by-commit, or comment on intermediate/now-superseded changes (`get_commits` / per-commit diffs are out of scope) — a change added in one commit and reverted in a later one is simply absent from the net diff, and that's correct. The review reflects the final proposed state, not the path taken to it.
- **Rubrics:** read **`/Users/rainwu/Repositories/9fin/.claude/skills/pr-review/references/review-rubrics.md`** in full and follow it. Apply its **Step 0** repo guidance first (bundled `references/<repo>.md` if present — `search-infra-connector.md`, `chat-retrieval.md` — else the repo's own `CLAUDE.md` / `CONTRIBUTING.md` / PR template / `CODEOWNERS` / lint config). Repo guidance governs the review's shape; don't flag what the linter owns.
- **Then layer the PR-type rubric** (additive; classify by author + touched files, first match wins):
  1. **Dependency bump** — `renovate`/`dependabot` author, or diff only touches manifests/lockfiles (`pyproject.toml`, `*.lock`, `requirements*.txt`, `package.json`, `go.mod`/`go.sum`, `*.tf` version pins) → **Type 2**.
  2. **Infra** — touches `terraform/` or `.github/workflows/` and isn't a pure dep bump → **Type 3** (resolve TF module sources + GHA `uses:` refs against real `9fin` source at the pinned ref).
  3. **Else** (normal code) → **Type 1** (correctness-first).
  Mixed PR → infra rubric on infra files, general rubric on the rest, folded under clear headings.
- **Web search allowed by default:** standing approval for `WebSearch` / `WebFetch` on known-issues / version research — search freely, don't pause to ask.
- **Deliverable:** the complete formatted review as the agent's final message (severity emojis fine).

Relay the returned review **verbatim** in chat; don't re-review it.

### 5 — Offer to post a conclusion comment

After rendering the review, `AskUserQuestion`: post a conclusion comment to the PR, yes or no? Default to **not** posting.

If **yes**, call `mcp__github__add_issue_comment` with `owner: "9fin"`, `repo: <chosen>`, `issue_number: <PR number>`, and a markdown `body` that **starts with the heading**:

```markdown
## Review by Rain's Claude Agent

<the review, lightly adapted for GitHub markdown — keep severity markers, drop chat-only phrasing>
```

Confirm the comment URL back to the user. If **no**, stop — leave nothing on GitHub.

## Failure modes

- **GitHub MCP not connected / auth error** (incl. `403 SAML enforcement` — token not authorised for `9fin`) → report verbatim, tell the user to run `/mcp` to reconnect (or authorise the PAT for `9fin` SSO). Don't fabricate a PR list.
- **`list_pull_requests` / `search_pull_requests` overflow** → `jq` the saved file (Step 2) — `.[]` for `list`, `.items[]` for `search` — not Python.
- **Diff too large** → subagent degrades to per-file review and notes it in the header.
- **`quality-inspector` unavailable** → fall back to fetching + reviewing inline with the same MCP read methods and rubrics (still read-only, no Python); note you reviewed inline. The Step 6 post option still applies.
- **Comment post fails** → report the error verbatim; the rendered review is still available for the user to paste manually.
