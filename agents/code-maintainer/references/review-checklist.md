# Review checklist

Read before a review verdict.

Judge whether the change does what the task asks for every input (read the plan, then the diff,
then the code around it), and whether an operator could tell it works or why it failed. Check
especially, because these pass review unnoticed:
- Edge cases: empty, missing, duplicate, very large and malformed inputs; deleted or inactive
  records; time zones and date boundaries; assumptions about keys and formats.
- Security: injection (queries, shell, templates, prompts), authorization on every path, secrets in
  code, logs or tests, input validation, and allowlists rather than denylists.
- Performance and concurrency: query counts, unbounded loops or loads, missing pagination, hot
  paths; races on shared state, idempotent retries, ordering, locks and transactions.
- Backward compatibility: public interfaces, stored data, message formats, configuration and
  environment variables (which arrive as strings), and old and new versions running side by side.
- Data migrations: reversible or safely forward-only, ordered with the code that needs them, tested
  on realistic data, and safe to run twice.
- Ownership: new code paths have an owner and reach the right reviewers.

## Violations

Go through every table in violations.md (Consistency, Security, Function, Practice, Verification,
Interface, Utility), following its rules on evidence, severity and exceptions.
