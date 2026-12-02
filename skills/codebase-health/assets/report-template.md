# codebase-health report template

Fill every section in this order. Write "none" when a section has nothing to report.
When the code exposes a secret, put "URGENT: secret exposed" on the first line, name the file, the
line and the kind of secret but never its value, say that it needs rotating, and stop there.

## Summary
<The overall health and the top finding, in three lines or fewer.>

## Findings
Up to five, ranked.

### 1. <title>
- Impact, effort and risk: <high, medium or low>; <small, medium or large>; <high, medium or low>
- In an area about to change: <yes or no>
- Ticket draft: <the draft>

## Changes since the previous report
Write "first report" when there are no previous key points.
- New: <finding>
- Worse: <finding, and how it changed>
- Improved: <finding, and how it changed>

## Other findings
- <one line each>

## Decisions that need a human call
- <design proposal: the problem, the options, and their trade-offs>

## Key points to remember
For the caller to store for the next run.
- <finding or measurement, with its value and date>
