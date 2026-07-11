# Review summary — Step 5 conclusion body + 5a/5b flow

Main flow reads this file when it reaches Step 5. Posting only happens with explicit user consent via `AskUserQuestion` (`header: "Post"`).

## Conclusion body

- **Heading:** `## Review by Rain's Claude Agent`.
- **No duplication:** if a finding has an inline suggestion (posted in 5b), the body only points to it in one line; the full explanation lives on the inline comment.
- **Suggestion recap** (only when inline suggestions land): `Left N inline \`\`\`suggestion\` edits on the blocking items.` — place this immediately before the verdict. Omit when none.
- **Verdict — last line of the body, no leading whitespace.** Even if the type rubric surfaced a `### Verdict — …` earlier, restate it here so it lands in the reader's eye. Format:

  ```
  ---
  <emoji> **Verdict — <label>**
  ```

  Vocabulary matches `type-code-change.md`/`type-dependency-bump.md`/`type-infra-change.md`:

  | Emoji | Label | Meaning |
  |---|---|---|
  | 🟢 | `good to go` | No blockers — safe to merge. |
  | 🟡 | `merge with care` | Non-blocking concerns worth flagging. |
  | 🔴 | `hold` | Blockers present — address before merge. |

  Repo-specific rubrics that use `APPROVE / REQUEST_CHANGES / NEEDS_DISCUSSION` map to 🟢 / 🔴 / 🟡. The verdict is a recommendation only — the GitHub review event is always `COMMENT`.

## 5a — No `SUGGESTIONS` block

`AskUserQuestion` (`header: "Post"`): *Post conclusion comment* or *Don't post*. If post → `add_issue_comment` (`owner: "9fin"`, `repo`, `issue_number`, `body`). Confirm URL.

## 5b — `SUGGESTIONS` block present

`AskUserQuestion` (`header: "Post"`): *Post review + N inline suggestions*, *Post conclusion comment only*, or *Don't post*. For option 1:

1. `pull_request_review_write` `method: "create"` — omit `event` (stays pending, no body).
2. `add_comment_to_pending_review` per record: `path`, `line`, `side: "RIGHT"`, `subjectType: "LINE"`; add `startLine`/`startSide` only when `start_line` present. Body: rationale line + fenced ` ```suggestion ` block. On `422` → skip that suggestion, continue, list skipped ones at the end.
3. `pull_request_review_write` `method: "submit_pending"` `event: "COMMENT"` with the conclusion body. Confirm URL + how many suggestions landed.

If `create` fails → offer 5a fallback. If `submit_pending` fails → tell user a pending review is left on the PR (they can submit or discard in the UI).
