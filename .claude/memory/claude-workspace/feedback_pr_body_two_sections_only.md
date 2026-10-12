---
name: pr-body-two-sections-only
description: "PR descriptions carry Summary and References only, 3 points max each — no reviewer notes, post-merge actions, or explanatory prose"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 61a91f67-20bb-48ce-a012-06238557c79b
  modified: 2026-09-25T13:17:32.305Z
---

A PR description has exactly two sections — **Summary** (≤3 intent bullets) and
**References** (≤3 links) — plus the `🤖` timestamp line and the Claude Code attribution.
Nothing else. No "Notes for reviewer", no "Post-merge actions", no "Why <file> is in
here", no "Still suspended", no loose paragraph after the bullets.

**Why:** extra sections are noise that pushes the diff down the page and disturbs
reviewers. Said 2026-09-25 after several PR bodies in one session accumulated
explanatory sections — each one felt individually justified, which is exactly the trap.

**How to apply:** context that seems too important to drop belongs in the commit message,
an inline thread on the line it concerns, or chat — not the body. If a caveat is genuinely
load-bearing it is a Summary bullet or it is nowhere. An auto-generated block a bot
appended (e.g. `<!-- CURSOR_SUMMARY -->`) is not ours; leave it.

Enforced as a **Body shape** check in `implement-issue`'s `references/verify.md`, which runs
on all three paths; the spec lives in `references/pr-initiation.md` § 5. Related:
[[pr-comments-stay-one-line]], [[commit-messages-one-line]], [[reports-terse-no-repeats]] —
the same preference for one channel carrying one thing, tersely.
