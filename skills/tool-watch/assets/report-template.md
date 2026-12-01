# tool-watch report template

Fill every section in this order. Write "none" when a section has nothing to report.

## Summary
The top recommendations, in three lines or fewer.

## Tools
One entry per tool, grouped as act now, plan, watch and ignore:

- <tool>: <current version> → <latest version>
  - Change type: security, end of life, major or minor
  - Status: keep, watch alternatives, evaluate replacement or replace
  - Risk: <one line>
  - Recommended action: upgrade now, plan, watch or ignore
  - Evidence: <links>
  - Re-check by: <YYYY-MM-DD>

## Trends mode only
One entry per core tool:

- <core tool>: <status>, <change since last run, or "unchanged">
  - <alternative>: <watching, worth a trial or not now>; <momentum in one line>; evidence: <links>
  - Re-check by: <YYYY-MM-DD>

## Alternatives to confirm
Trends mode only. Followed only once the caller confirms them.

- <core tool>: <alternative> — <why credible>; <biggest gap against the incumbent>

## Replace mode only
- Verdict: replace, trial first, or keep; confidence: <high, medium or low>
- Hard constraints: <pass or the failing one>
- Coverage of the features the stack uses: <covered, covered differently, missing>
- Migration size and reversibility: <one line each>
- Cost of ownership against the incumbent: <one line>
- Trial plan, when needed: <decision, workload, exit criteria, stop conditions, time box, teardown>
- What would change the verdict: <one line>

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
