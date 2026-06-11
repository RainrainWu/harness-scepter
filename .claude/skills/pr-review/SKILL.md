---
name: pr-review
description: Reviews a GitHub pull request in a 9fin repo via the GitHub MCP server. Asks which repo first (5 workspace repos as quick picks), lists its open PRs — prioritising ones assigned to you or where your review is requested — lets the user pick one via an arrow-key picker (top 4 as quick picks, "Other" to type any number), then renders a read-only review in chat. When a blocking issue has a concrete localized fix, it drafts GitHub suggestion (```suggestion) edits in the report. After the review it offers — only with explicit consent — to post a single COMMENT review back to the PR carrying the conclusion plus those inline suggestion comments; it never approves, requests changes, merges, or commits directly. Triggers when the user runs `/pr-review`, or asks things like "review a PR", "review my PRs", "what PRs are waiting on my review", "what PRs need reviewing", "look at open PRs", "check the open PRs in a repo".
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
  version: 1.6.1
  category: code-review
  tags: [github, pull-request, code-review]
  mcp-server: github
---

# PR Review

Pick an open GitHub PR in a 9fin repo, produce a focused review in chat, and optionally post it back. Org is always **`9fin`**.

## Critical rules

1. **Writes only on the Step 5 post path, and only with consent.** Until the user explicitly opts in at Step 5, every step is read-only. The *only* permitted writes, all in Step 5, are:
   - a single plain **conclusion comment** via `mcp__github__add_issue_comment` (when there are no inline suggestions), **or**
   - a single neutral **COMMENT review** carrying the conclusion as its body plus inline **`​```suggestion`** comments — via `mcp__github__pull_request_review_write` (`method: "create"` then `method: "submit_pending"` with `event: "COMMENT"`) and `mcp__github__add_comment_to_pending_review`.

   The review event is **always `COMMENT`** — never `APPROVE`, never `REQUEST_CHANGES`. Suggestions propose edits the PR author click-applies; the skill **never commits, merges, edits files directly, resolves/unresolves threads, or deletes anyone's content** — even if asked. No `merge_*`, no `APPROVE`/`REQUEST_CHANGES`, no `resolve_thread`/`unresolve_thread`.
2. **The subagent is strictly read-only.** Steps 4–5 run inside a `quality-inspector` Agent call so the diff stays out of main context. It fetches + analyses + returns the review text **and the structured suggestion list** (Step 4) only — no GitHub writes, no working-tree changes. Every write is performed by the *main flow* in Step 5, never the subagent.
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
- **Read-only mandate (hard rule):** no GitHub writes, no working-tree changes — fetch, analyse, return the review text plus the `SUGGESTIONS` trailer (below) only. The main flow does any posting.
- **Fetch via `mcp__github__pull_request_read` in parallel:** `method: "get"` (metadata), `"get_diff"` (core), `"get_files"` (scope, `perPage: 100`), `"get_check_runs"` or `"get_status"` (CI). If `get_diff` is too large, degrade to per-file review via `get_files` + targeted reads and say so in the header. No Python — use `jq` / MCP pagination for oversized output.
- **Review the net diff only — latest commit vs target branch.** `get_diff` returns GitHub's cumulative `base...head` (three-dot) diff: the net change the PR's head commit introduces relative to the base/target branch, **regardless of how many commits are on the branch**. Review *that* and only that. Do **not** walk the PR's individual commits, diff commit-by-commit, or comment on intermediate/now-superseded changes (`get_commits` / per-commit diffs are out of scope) — a change added in one commit and reverted in a later one is simply absent from the net diff, and that's correct. The review reflects the final proposed state, not the path taken to it.
- **Rubrics:** read **`/Users/rainwu/Repositories/9fin/.claude/skills/pr-review/references/review-rubrics.md`** in full and follow it. Apply its **Step 0** repo guidance first (bundled `references/<repo>.md` if present — `search-infra-connector.md`, `chat-retrieval.md` — else the repo's own `CLAUDE.md` / `CONTRIBUTING.md` / PR template / `CODEOWNERS` / lint config). Repo guidance governs the review's shape; don't flag what the linter owns.
- **Then layer the PR-type rubric** (additive; classify by author + touched files, first match wins):
  1. **Dependency bump** — `renovate`/`dependabot` author, or diff only touches manifests/lockfiles (`pyproject.toml`, `*.lock`, `requirements*.txt`, `package.json`, `go.mod`/`go.sum`, `*.tf` version pins) → **Type 2**.
  2. **Infra** — touches `terraform/` or `.github/workflows/` and isn't a pure dep bump → **Type 3** (resolve TF module sources + GHA `uses:` refs against real `9fin` source at the pinned ref).
  3. **Else** (normal code) → **Type 1** (correctness-first).
  Mixed PR → infra rubric on infra files, general rubric on the rest, folded under clear headings.
- **Web search allowed by default:** standing approval for `WebSearch` / `WebFetch` on known-issues / version research — search freely, don't pause to ask.
- **Draft suggested code changes for blocking issues.** For each 🔴 blocking finding (and any 🟡 the rubric gives a concrete fix for) whose fix is a **small, localized edit to lines that appear in the diff**, draft the corrected code as a GitHub **`​```suggestion`** block — see the rubric's *"Suggested changes"* section. A suggestion replaces the exact line range it's anchored to, so it must target lines on the **RIGHT** side of the diff (added/context lines in the new file state) and contain the *full replacement* for those lines. Skip suggestions for non-local fixes (new files, multi-file refactors, design changes) — keep those as prose and say *"no inline suggestion — change isn't line-local."* Never invent line numbers; take them from the diff hunks.
- **Deliverable:** the complete formatted review as the agent's final message (severity emojis fine), ending with a **machine-readable `SUGGESTIONS` block** the main flow uses to post inline comments — omit the block entirely if there are no line-local suggestions. One fenced ```text block, one record per suggestion:

  ```text
  SUGGESTIONS
  ---
  path: retrieval/chunker.py
  start_line: 118
  line: 120
  side: RIGHT
  rationale: Guard against empty `chunks` before indexing.
  suggestion:
      if not chunks:
          return []
      return chunks[0]
  ---
  path: ...
  ```

  `start_line` is omitted for a single-line suggestion (`line` alone). `suggestion:` is the literal replacement text for lines `start_line`–`line` (verbatim, preserving indentation), **not** wrapped in ` ```suggestion ` fences — the main flow adds those. Keep `rationale` to one line.

Relay the returned review **verbatim** in chat; don't re-review it. If a `SUGGESTIONS` block is present, render the review's human-readable *Suggested changes* section but keep the raw `SUGGESTIONS` block out of the chat output (it's posting metadata) — note simply how many inline suggestions are ready.

### 5 — Offer to post (conclusion ± inline suggestions)

Default to **not** posting. What you offer depends on whether the subagent returned a `SUGGESTIONS` block.

**The conclusion body** (used by both paths) starts with the heading:

```markdown
## Review by Rain's Claude Agent

<the review, lightly adapted for GitHub markdown — keep severity markers, drop chat-only phrasing>
```

Preserve the review's structure as the rubric produced it — in particular, for a **multi-package dependency bump** (Type 2) keep the **Bumps table** and the **per-package subsections** intact; don't flatten them back into one bullet list.

**No duplication between the body and the inline comments (5b).** A COMMENT review renders its body *and* every inline thread on the same page, so any text repeated in both reads twice. When a finding has an inline suggestion (i.e. it appears as a `SUGGESTIONS` record posted in 5b step 2), the **full explanation lives on the inline comment, not in the body** — the body must only *point* to it in one line (severity + `file:line` + a short label), e.g. `🔴 \`renovate.json:3–6\` — match\* keys at top level are ignored; fix inline below.` Do **not** restate that finding's rationale paragraph or its `​```suggestion` code block in the body. Findings that have **no** inline suggestion stay written out in full in the body as normal. Close the body with a single summary line of how many inline suggestions were left (`Left N inline \`​```suggestion\` edits on the blocking items.`). In short: each finding's detail appears **once** — inline if it has a suggestion, in the body otherwise. (This whole rule is moot on the 5a plain-comment path, where there are no inline comments — the body carries every finding in full.)

#### 5a — No `SUGGESTIONS` block (plain conclusion)

`AskUserQuestion`: post a conclusion comment to the PR, yes or no? If **yes**, call `mcp__github__add_issue_comment` with `owner: "9fin"`, `repo: <chosen>`, `issue_number: <PR number>`, `body:` the conclusion body above. Confirm the comment URL. If **no**, stop — leave nothing on GitHub.

#### 5b — `SUGGESTIONS` block present (review + inline suggestions)

`AskUserQuestion` (`header: "Post"`, single-select) with three options — tell the user how many suggestions are ready:

1. **Post review + N inline suggestions** — the conclusion as a COMMENT review, with each suggestion as an inline `​```suggestion` comment.
2. **Post conclusion comment only** — no inline suggestions (falls back to the 5a `add_issue_comment` path).
3. **Don't post** — leave nothing on GitHub.

For option 1, run this sequence — **stop and report if any step errors; never retry a write blindly**:

1. **Create the pending review.** `mcp__github__pull_request_review_write` with `method: "create"`, `owner: "9fin"`, `repo: <chosen>`, `pullNumber: <n>` — **omit `event`** so it stays pending (do *not* pass a body here).
2. **Add each suggestion** (one call per `SUGGESTIONS` record). `mcp__github__add_comment_to_pending_review` with `owner`, `repo`, `pullNumber`, `path`, `line` (= the record's `line`), `side: "RIGHT"`, `subjectType: "LINE"`; include `startLine` (= `start_line`) and `startSide: "RIGHT"` only when `start_line` is present. `body`:

   ````markdown
   <rationale, one line>

   ```suggestion
   <the record's suggestion text, verbatim>
   ```
   ````

   If a single `add_comment_to_pending_review` fails (e.g. the line isn't part of the diff → `422`), **skip that one suggestion, keep going**, and list the skipped ones to the user afterwards — don't abandon the whole review.
3. **Submit the review.** `mcp__github__pull_request_review_write` with `method: "submit_pending"`, `event: "COMMENT"` (never `APPROVE`/`REQUEST_CHANGES`), `body:` the conclusion body, plus `owner`/`repo`/`pullNumber`.

Confirm the submitted review URL and how many suggestions landed (and any skipped). If creating the pending review fails, report verbatim and offer the 5a plain-comment fallback. If a pending review was created but submit fails, tell the user a pending review is left on the PR (they can submit/discard it in the GitHub UI) — do **not** silently `delete_pending` unless they ask.

## Failure modes

- **GitHub MCP not connected / auth error** (incl. `403 SAML enforcement` — token not authorised for `9fin`) → report verbatim, tell the user to run `/mcp` to reconnect (or authorise the PAT for `9fin` SSO). Don't fabricate a PR list.
- **`list_pull_requests` / `search_pull_requests` overflow** → `jq` the saved file (Step 2) — `.[]` for `list`, `.items[]` for `search` — not Python.
- **Diff too large** → subagent degrades to per-file review and notes it in the header.
- **`quality-inspector` unavailable** → fall back to fetching + reviewing inline with the same MCP read methods and rubrics (still read-only, no Python); note you reviewed inline. You still produce the `SUGGESTIONS` block and the Step 5 post option still applies.
- **An inline suggestion is rejected** (`422` — line not in the diff, or outside an addressable hunk) → skip that suggestion, keep adding the rest, and list the skipped ones with their `file:line` so the user can leave them manually. A suggestion can only anchor to a line the diff actually shows.
- **Pending review left dangling** (suggestions added but `submit_pending` failed) → tell the user there's an unsubmitted pending review on the PR; they can submit or discard it in the GitHub UI. Don't auto-`delete_pending` unless asked.
- **Comment / review post fails outright** → report the error verbatim; the rendered review (and any drafted suggestions) is still in chat for the user to paste manually.
