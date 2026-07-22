# Review summary — Step 5 conclusion body + posting flows

Loaded when Step 5 fires. Posting only happens with explicit user consent via `AskUserQuestion`. Each PR is independent — no batched cross-PR posts.

## Conclusion body

- **Heading:** `## Review by Rain's Claude Agent`.
- **No duplication:** if a finding has an inline suggestion (posted separately), the body points to it in one line; the full explanation lives on the inline comment.
- **Suggestion recap** (only when inline suggestions land): `Left N inline \`\`\`suggestion\` edits on the blocking items.` — place immediately before the verdict. Omit when none.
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

### Without a `SUGGESTIONS` block — one call

```
pull_request_review_write
  method: "create"
  body:   <conclusion body>
  event:  <per table above; omit to leave pending>
```

### With a `SUGGESTIONS` block — three-step

1. `pull_request_review_write` `method: "create"` — no `event`, no body (stays pending).
2. `add_comment_to_pending_review` per suggestion: `path`, `line`, `side: "RIGHT"`, `subjectType: "LINE"`; add `startLine`/`startSide` when `start_line` present. Body: rationale + fenced ` ```suggestion ` block. On `422`, skip that suggestion, continue, list skipped ones at the end.
3. **Leave-pending path**: skip this step. **Submit path**: `pull_request_review_write` `method: "submit_pending"` with the conclusion body + `event` per table.

## Confirmation + failure

- Confirm the review URL as each post lands + how many suggestions attached.
- On pending posts (non-renovate default), remind Rain once per PR: *"Left as pending on GitHub — click Submit review when ready."*
- `create` fails → surface error, stop for that PR (other PRs continue independently).
- `add_comment_to_pending_review` `422` on one suggestion → skip, continue, list skipped in the confirmation.
- `submit_pending` fails → pending review is left on the PR; Rain submits or discards in the UI.
- Any other error → report verbatim; review + suggestions stay in chat for manual paste.
