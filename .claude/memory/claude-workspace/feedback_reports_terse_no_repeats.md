---
name: feedback-reports-terse-no-repeats
description: "Rain wants generated reports terse and non-repetitive — one sentence per takeaway, each figure shown once, framed as \"does the system work\""
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 1fe6e551-a5f5-4613-bcc7-a32c2f27aef9
  modified: 2026-08-21T12:19:52.585Z
---

For any report I generate (artifacts, digests, status summaries), Rain wants: **one sentence per takeaway**, no
multi-sentence explanatory prose, **each figure appearing exactly once** in the section that owns it, and the
framing to be *can I judge whether this works* rather than a tour of the data. He also prunes signals that look
informative but aren't actionable — autoscaled task counts, benign deploy restarts — while keeping the ones
nothing else surfaces (`OOMKilled`, non-zero exits).

**Why:** he reads these as instrument panels, not write-ups. Repeating the error rate in a summary tile and again
in its own section makes him scan the same number three times to reach a verdict he wanted on line one.

**How to apply:** draft the verdict sentence first, then include only data that changes it. When a number is
worth showing twice, the section boundary is wrong. Explaining what a threshold means, or why a signal matters,
is padding — he knows the service. Same instinct as [[feedback-pr-comments-stay-one-line]].
