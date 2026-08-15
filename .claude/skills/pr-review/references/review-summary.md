# Review summary — Step 5 conclusion body + posting flows

Loaded when Step 5 fires. Posting only happens with explicit user consent via `AskUserQuestion`. Each PR is independent — no batched cross-PR posts.

## Conclusion body (top-level review body)

- **Heading:** `## Review by Rain's Claude Agent`.
- **What belongs here:** verdict + un-anchored findings (missing tests, CI failures, general design notes) + Approved / confirmation bullets. Compact.
- **What does NOT belong here:** anchored Critical / Warning findings — those become inline comments (their own threads) per Critical rule 2. Never duplicate them in the body. A one-line reference is fine (`3 inline threads on src/config.py`).
- **Inline recap** (when the SUGGESTIONS trailer is non-empty): `Left N inline threads (K clickable \`\`\`suggestion\`, M discussion comments).` — immediately before the verdict. Omit when trailer is empty.
- **Verdict — last line of the body, no leading whitespace.**

  ```
  ---
  <emoji> **Verdict — <label>**
  ```

  | Emoji | Label | Meaning |
  |---|---|---|
  | 🟢 | `good to go` | No blockers — safe to merge. |
  | 🟡 | `merge with care` | Non-blocking concerns worth flagging. |
  | 🔴 | `hold` | Blockers present — address before merge. |

  Renovate PRs: the verdict pre-selects the review event. Non-renovate PRs: the verdict is a recommendation only — skill never `APPROVE`s / `REQUEST_CHANGES` non-renovate.

## Event mapping — pick this by branch + user choice

| Author | User picked | `event` field | Post shape |
|---|---|---|---|
| `renovate[bot]` | Approve | `APPROVE` | submit immediately |
| `renovate[bot]` | Request changes | `REQUEST_CHANGES` | submit immediately |
| `renovate[bot]` | Comment | `COMMENT` | submit immediately |
| non-renovate | Leave pending *(default)* | *(omit)* | leave pending on GitHub |
| non-renovate | Submit as COMMENT now | `COMMENT` | submit immediately |
| any | Don't post | — | skip; review stays in chat |

## API sequence

Every path uses `pull_request_review_write` (never `add_issue_comment` — only reviews carry pending state).

### Standard three-step flow

Fires whenever the SUGGESTIONS trailer has at least one entry — anchored findings become inline threads.

1. `pull_request_review_write` `method: "create"` — no `event`, `body` = conclusion body (verdict + un-anchored findings + Approved). The review stays pending; body contains no anchored findings.
2. `add_comment_to_pending_review` **once per SUGGESTIONS trailer entry** (see `references/suggestions.md` for the entry shape):
   - Always: `path`, `line`, `side: "RIGHT"`, `subjectType: "LINE"`; add `startLine` / `startSide` when `start_line` present.
   - `suggestion:` field **present** → body = `rationale` + fenced ` ```suggestion ` block (clickable Apply-in-UI).
   - `suggestion:` field **absent** → body = `rationale` alone (plain inline comment — a discussion thread pinned to the code, no click-to-apply).
   - On `422` (line no longer in the diff, unresolvable range), skip that entry, continue, list skipped ones in the confirmation.
3. **Leave-pending path**: skip this step. **Submit path**: `pull_request_review_write` `method: "submit_pending"` with the conclusion body + `event` per the table.

### No-anchored-findings shortcut — one call

Fires only when the SUGGESTIONS trailer is empty (every finding is un-anchored — e.g. missing tests, CI failures, general design notes).

```
pull_request_review_write
  method: "create"
  body:   <conclusion body>
  event:  <per table above; omit to leave pending>
```

## Confirmation + failure

- Confirm the review URL as each post lands + inline-thread count split by kind: e.g. `Left 5 inline threads (2 clickable suggestions, 3 discussion comments).`
- On pending posts (non-renovate default), remind Rain once per PR: *"Left as pending on GitHub — click Submit review when ready."*
- `create` fails → surface error, stop for that PR (other PRs continue independently).
- `add_comment_to_pending_review` `422` on one entry → skip, continue, list skipped in the confirmation.
- `submit_pending` fails → pending review is left on the PR; Rain submits or discards in the UI.
- Any other error → report verbatim; review + trailer entries stay in chat for manual paste.
