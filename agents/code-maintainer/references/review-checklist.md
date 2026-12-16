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

## Consistency with the repository

These need reasoning rather than a linter, and pass review because each change works on its own.
Look for every one before ranking.

Learn the convention from the code nearest in kind to the change: modules in the same package or
layer, and modules doing the same kind of work (other models, clients, handlers, jobs). Where the
repository's own instructions or your memory of it state a convention, that comes first; a change
that follows it is no break, even where neighbors differ. Cite the precedent a finding departs from,
a file and line; without one it is a preference, so drop it. When the nearest modules are split,
it is a question for the author, not a break.
- Duplicate capability: a new dependency, library, helper or abstraction that does what an existing
  one already does.
- A second way of doing what the repository does one way: modeling data, validating input, handling
  errors, configuration, logging, calling another service.
- A closed set of values (states, kinds, modes) written as bare literals where the repository names
  such sets in one place.
- Misplaced responsibility: code in a module or layer that does not own its concern, or a dependency
  against the direction the layers point.
- Bypassing an owning interface: reaching past the module, client or service that owns a concern.

Rank each by its impact, never by its kind: the same break can be must-fix or should-fix. Report its
reach (one function, a module, a shared or public interface, stored data) and whether others are
likely to copy it.

When the owner points out a break a review missed, add the convention to the repository's notes in
memory, so the next review checks it.
