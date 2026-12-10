# codebase-health prioritization

How to rank the findings and keep the list short. Read this before ranking the findings.

## Scoring

Score each finding on three dimensions:
- Impact on reliability or delivery: high, medium or low. Untested irreversible side effects are
  high impact, however rarely the code changes. A missing static check is medium impact, and high
  when the problems it would catch already recur in the window.
- Effort to fix: small (under a day), medium (up to a week) or large (longer).
- Risk of the fix: high, medium or low.

## Ranking

1. Rank by impact, highest first. A finding in an area about to change ranks one level higher: fix
   what you are about to touch.
2. Break ties by effort, smallest first, and then by risk, lowest first.

## Limits

- Skip anything already tracked, and anything too small to deserve a ticket, such as a fix of under
  an hour that fits into the next change to the same file.
- Keep at most five findings. Mention the rest in one line each.
