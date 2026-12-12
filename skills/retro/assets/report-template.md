# retro report template

The report for the owner. Fill every section in this order. Write "none" when a section has nothing
to report. One item per bullet, one line each; never a paragraph where a list works.

## Summary
<What the window showed and what is proposed, in three lines or fewer.>

| # | Priority | Category | Proposal |
|---|---|---|---|
| 1 | <🔴 High, 🟡 Medium or 🟢 Low> | <category emoji and name> | <title> |

## What happened
- ✅ Went well: <count>
  - <pattern>: <link>
- 🐢 Friction: <count>
  - <pattern>: <link>
- ❌ Failures: <count>
  - <pattern>: <link>

## Changes due for a check
- <change>: <the effect observed, with links>; <remove entry, revert or keep entry>

The caller deletes each "remove entry" item from the bot's retro-log.md in the same pull request
as the proposals.

## Proposals
One to three, highest priority first, each as a full proposal with its retro-log entry. None only
when the window held no activity.

## Tool proposals
For other repositories, as ticket drafts for the owner.
- <priority emoji> <repository>: <the check (lint rule, type, test or CI gate)>
  - Catches: <the pattern>
  - Incidents: <links>

## Feedback for the owner
Up to three, highest priority first.
- <priority emoji> <👤 Owner process or 🔐 Tool permissions>: <the finding>
  - Evidence: <links>
  - Suggested change: <in the owner's process or permissions>

## Memory lines to remove
- <the exact line>: <why it is wrong>

## Data gaps
- <sources that were unavailable or incomplete>
