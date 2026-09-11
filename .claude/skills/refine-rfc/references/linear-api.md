# Linear API — what the flow uses

**The MCP covers the whole flow.** Reads (`get_document`, `list_comments`, `list_documents`, `get_issue`),
document writes (`save_document`), comment replies (`save_comment` with `parentId`), and the initiation-path
status advance (`save_issue`). Selection is by comment `author`, which `list_comments` returns. **No GraphQL
and no API key are needed for any step.**

Two things the MCP genuinely cannot do, and neither is in the flow any more: **read a comment's reactions**
and **set a thread's resolution**. Refinement replies instead of resolving, and Rain clears the threads.

## `london-timestamp.sh` — the only script the flow calls
Emits `date -Iseconds` in Europe/London for the 🤖 headline. A script rather than an inline command because a
bare `TZ=` prefix trips Claude Code's environment-variable check. Invoke with the absolute path:
`bash /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/refine-rfc/scripts/london-timestamp.sh`.

## `linear-gql.sh` — retained, unused by the flow
Kept for ad-hoc use; **no step invokes it**. Never compose a mutation or build a `curl` by hand — a new
operation is a new subcommand here.

| command | args | does |
|---|---|---|
| `reactions` | `<comment-id>` | returns `reactionData` — never exercised against a live key; `reactionData`'s shape is unverified |
| `resolve` | `<root-id> [reply-id]` | resolves a thread; `<root-id>` is the comment whose `parentId` is null |
| `unresolve` | `<root-id>` | reopens a thread — only to undo a resolve this pipeline made, never one a human closed |

**Exit codes:** `0` success · `2` key missing · `3` key present but **empty** · `64` bad usage · `65`
malformed id · `66` non-2xx HTTP · `67` GraphQL `errors`.

**The empty-key trap, observed 2026-09-11.** `security` exits `0` returning nothing, curl sends an empty
`Authorization` header, and Linear answers 401 — indistinguishable from a bad credential. An interactive
`security add-generic-password -w` driven through a tool harness stores exactly that, three times running.
Set it from a clipboard instead — `-w "$(pbpaste)"` — or in a real terminal, then confirm the length:
`security find-generic-password -s linear-api -a "$USER" -w | wc -c` (expect ~49, not 1).

## The key, if ever needed
A personal API key in the macOS keychain under service `linear-api`, read inside the script so it never
reaches a tool call, a transcript, or a tracked file. **Never put it in `.claude/settings.json`** — this repo
is version-controlled. Auth is `Authorization: <API_KEY>` — raw, **not** `Bearer`.

## Provenance
Verified 2026-09-09 against three mirrors of Linear's published schema: `commentResolve(id: String!,
resolvingCommentId: String)`, `commentUnresolve(id: String!)`, `Comment.reactionData: JSONObject!`,
`Comment.url`, `resolvedAt`. Reactions being MCP-invisible was tested with a positive control: reacting to a
comment bumped `updatedAt` but returned no reactions field.
