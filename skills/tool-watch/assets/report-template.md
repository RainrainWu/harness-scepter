# tool-watch report template

Fill every section in this order. Write "none" when a section has nothing to report.

## Summary
The top recommendations, in three lines or fewer.

## Tools
One entry per tool, grouped as act now, plan, watch and ignore:

- <tool>: <current version> → <latest version>
  - Change type: security, end of life, major or minor
  - Radar ring: adopt, trial, assess or hold
  - Risk: <one line>
  - Recommended action: upgrade now, plan, watch or ignore
  - Evidence: <links>
  - Re-evaluate by: <YYYY-MM-DD>

## Size mode only
- Working branch: <the branch that holds the draft>
- Files touched: <list>
- Build and test results: <commands run and their outcome>
- What broke: <file, error and cause for each break>
- Effort estimate: <small, medium or large, and what it is based on>

## Decisions that need a human call
- <decision, the options, and what it waits on>

## Version discrepancies
Only when run inside the repository; otherwise write "not checked".

- <tool>: the caller's record says <version>; the lock file says <version>; <lock file path>

## Data gaps
- <sources that were unreachable or incomplete>
