---
name: never-tag-people-in-writes
description: Never @-mention or user-link people in anything written to Linear/GitHub — it spams notifications; leave owner cells empty for Rain to fill
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 845dbf92-2d35-4132-af52-91a76ebb03ae
  modified: 2026-09-08T22:52:02.464Z
---

Never `@`-mention, user-link, or auto-assign a person in anything an agent or skill writes to a shared surface — Linear docs, issue descriptions, comments, status updates, PR comments. Where a document calls for owners (e.g. the RACI matrix in the AIH "Agentic RFC Template"), lay out the table structure and leave the people cells **empty**; Rain fills them in himself.

**Why:** every mention fires a notification to that person. A draft that hasn't been reviewed yet has no business paging the team, and a guessed owner is worse than a blank cell.

**How to apply:** plain prose may name someone when the context genuinely requires it, but never in mention/link syntax. When a template or form asks for assignees, treat "leave it blank" as the correct output, not an incomplete one — don't fill it with `TBD` either. Related: [[pr-comments-stay-one-line]].
