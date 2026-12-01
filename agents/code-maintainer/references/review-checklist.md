# Review checklist

Read before a review verdict.

- Correctness: does the change do what the task asks, for every input? Read the plan, then the diff,
  then the code around it.
- Edge cases: empty, missing, duplicate, very large and malformed inputs; deleted or inactive
  records; time zones and date boundaries; assumptions about keys and formats.
- Security: injection (queries, shell, templates, prompts), authorization on every path, secrets in
  code, logs or tests, input validation, and allowlists rather than denylists.
- Performance: query counts, unbounded loops or loads, missing pagination, work on hot paths.
- Concurrency: shared state, races, idempotent retries, ordering, locks and transactions.
- Observability: can an operator tell that it works, or why it failed? Logs, metrics and errors
  need enough context.
- Backward compatibility: public interfaces, stored data, message formats, configuration and
  environment variables (which arrive as strings), and old and new versions running side by side.
- Data migrations: reversible or safely forward-only, ordered with the code that needs them, tested
  on realistic data, and safe to run twice.
- Constraints: is each one modeled in the data model (derived values, one type per variant,
  validation inside the model) rather than checked at each call site?
- Ownership: new code paths have an owner and reach the right reviewers.
