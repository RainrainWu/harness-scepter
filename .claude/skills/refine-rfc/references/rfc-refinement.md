# Path — RFC refinement

The document exists. Ends with it revised and every thread Rain authored answered with one reply, or with
nothing written. **collect context → refine and answer → verify.**

## Rain's comments are the work list
Every unresolved thread Rain authored is work. `list_comments` carries `author`, so selection is pure MCP — a reaction is neither required nor read.

- **Selected** = a thread Rain authored with `resolvedAt: null` → address it, reply once.
- **Not selected** = anyone else's thread. Context only: no edit, no reply.
- **Already resolved** (`resolvedAt` non-null) is left alone — a human closed it.

## Replies
One per selected thread, one line, prefixed 🤖 so agent replies stay greppable:

| reply | meaning |
|---|---|
| `🤖 Addressed` | the point landed in the document |
| `🤖 Not adopted — <reason>` | deliberately declined; a bare "Addressed" on a point you did not act on is a false record |

**No resolve.** The reply is the whole acknowledgement — Linear's resolution needs a GraphQL mutation the MCP
cannot reach, so threads stay open for Rain to clear. **Nothing in this skill needs the keychain key.**

## 1 — Collect the context
The brief ([`architect-brief.md`](architect-brief.md)) supplies the comment clusters, the current content for
`patch` anchors, and a thread inventory: root id (`parentId: null` — the reply target), `url`, `author`,
`quotedText` or `—`, `resolvedAt`, and what it asks for. Its clustering and
grounded-vs-assumed split are **taken as given**; contradict them only after reading the code. The headline
timestamp only explains why a thread is listed — authorship decides whether to act. Step 2.5's answers ride in
the same file as `## Clarifications — answered`; a `left open` answer ships one `> ⚠️ **Open question** — …` line.

Gate before drafting, never invent a revision: **zero comments**, or none of Rain's → `Proceed on prompt
guidance only` / `Cancel`. Relay N threads read, M selected, K already resolved — naming the M.

## 2 — Refine and answer
One `Agent` call — `subagent_type: rfc-editor`, `run_in_background: true`, **draft only**. Pass `mode: refine`,
the brief **path**, the document `id`, the current content, the inventory with selected threads marked, and Rain's
steering, which outranks anything inferred. Scope is Rain's threads only; if someone else's looks important, say so in the relay and let Rain raise it himself.

Render the draft, then the change summary — **Changes** (one line per section touched, naming the comment and
who raised it), **Held back** (with reasons), **Unverified claims** — then the shared gate (SKILL.md § The
gate). `Post` performs two writes **in this order**:

1. **Document** — `save_document`, same `id`, with **`icon: Claude`** ([`rfc-layout.md`](rfc-layout.md#document-icon))
   so an older document acquires it, preferring a **`patch`** of anchored ops: atomic, every untouched section
   byte-identical. Full `content` only for a structural rewrite. The first op replaces the headline (verb
   `refined`, new timestamp; `prepend` if absent), and a legacy `**Contents**` block goes in the same `patch`.
2. **Replies** — one 🤖 reply per selected thread via `save_comment` (`parentId` = the root).

The order is load-bearing: a reply claiming a change before it lands is a lie in the record. Every reply notifies that thread's participants — one per thread, never one per comment, never an `@`-mention, and never edit anyone else's comment.

## 3 — Verify
Execute [`verify.md`](verify.md) — its refinement checks prove every thread of Rain's was answered.

## Failure modes
| Situation | Action |
|---|---|
| Comments all on one sentence | Refine that sentence only; leave the rest byte-identical |
| Selected threads contradict | Draft what Rain's steering supports; log it under `Held back`, answer the loser `🤖 Not adopted` |
| Comment asks for what the code can't support | Keep the original, add `> Considered, not adopted — <reason>`, answer `🤖 Not adopted` |
| Document changed since the brief | Re-read first: stale anchors mismatch, and full content would clobber a human edit |
| `patch` anchor matches zero or many times | Report verbatim; re-anchor on a longer snippet; never fall back to full `content` to force it |
| `save_comment` fails on a thread | Report verbatim with its `url`; the document stands, that thread unanswered |
