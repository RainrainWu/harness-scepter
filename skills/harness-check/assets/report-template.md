# harness-check report template

Fill every section in this order. Write "none" when a section has nothing to report.

## Result
<pass or fail>: <one line on why>

## Script
- Exit code: <code>
- Violations:
  - <path:line: message, exactly as printed>

## Judgment checks
Base: <branch, or "whole repository">; changed files: <count>
- <file>: <the rule from references/rules.md>, <what is wrong>, <the fix>

## Data gaps
- <anything that could not be checked, and why>
