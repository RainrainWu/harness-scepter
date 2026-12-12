# retro report template

The report for the owner. Fill every section in this order. Write "none" when a section has nothing
to report.

## Summary
<What the window showed and what is proposed, in three lines or fewer.>

## What happened
- Went well: <count>; <the patterns, with links>
- Friction: <count>; <the patterns, with links>
- Failures: <count>; <the patterns, with links>

## Changes due for a check
- <change>: <the effect observed, with links>; <remove entry, revert or keep entry>

The caller deletes each "remove entry" item from the bot's retro-log.md in the same pull request
as the proposals.

## Proposals
One to three, each as a full proposal with its retro-log entry. None only when the window held no
activity.

## Tool proposals
For other repositories, as ticket drafts for the owner.
- <repository>: <the check (lint rule, type, test or CI gate)>; catches <the pattern>; incidents:
  <links>

## Feedback for the owner
Up to three.
- <the finding, the evidence, and the suggested change in the owner's process or permissions>

## Memory lines to remove
- <the exact line, and why it is wrong>

## Data gaps
- <sources that were unavailable or incomplete>
