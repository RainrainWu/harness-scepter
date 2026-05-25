# Log summarization reference — check-backfill

Consult this **only after** the user has opted into a log summary (Step 6 in `SKILL.md`). Goal: produce a focused, accurate summary that doesn't misclassify benign skip lines as failures.

## How to call

Use the env-matching CloudWatch MCP server:

- staging → `mcp__cloudwatch-staging__analyze_log_group`
- production → `mcp__cloudwatch-production__analyze_log_group`

Pass the `awslogs-group` resolved in Step 5. **Default time range: `now - 1h` → `now`.** Widen only if the user explicitly asked about the whole task lifetime *and* the task `stoppedAt` is more than 1h in the past — then use `startedAt - 5m` → `stoppedAt + 5m`.

For sharper results on a failed run, follow up with `execute_log_insights_query` filtered to the specific log stream `<awslogs-stream-prefix>/backfill-task/<task-id>`.

## Benign skip lines — do NOT count as errors

The backfill emits high-volume `INFO`-level `Skipping ...` lines for documents intentionally excluded from the run. These are **expected behavior, not failures** — they dominate log volume but are not actionable. Source: `pipeline/v2/services/backfill/task_backfill.py` and `task_reindex.py`.

Treat as benign / informational:

- `Skipping <key> as it is not published` — transcript not yet published
- `Skipping <key> - outside specified date range` — date filter
- `Skipping <key> as it has already been backfilled` — idempotency guard
- `Skipping <key> - not of type <document_type>` — type filter
- `Finished processing source URI. Total: <N>, Skipped: <M>` — summary line
- `Finished full re-index. Total skipped: <N>` — summary line
- `No date range supplied, skipping date check` — config message
- `Limit of <N> has been reached` — `--limit` hit, intentional early exit

A high `Skipped:` total is **not** by itself a problem — it just reflects how restrictive the run's filters were. Report it separately from the error count (e.g. `skipped 12,403 docs · 0 errors`).

## Real failures — DO count as errors

These contribute to a `n_skipped` counter in code but **are** real exceptions:

- `Error determining action for <uuid>: ...` — exception in `task_reindex.reindex_from_source_uri`
- `Error processing <key>: ...` — exception in `task_reindex.run`
- `Error parsing JSON from <source_uri>: ...` — malformed manifest
- Anything with `Traceback`, `ERROR`, or non-2xx HTTP

When phrasing the summary: **distinguish "documents skipped" (filter logic, fine) from "documents that errored" (exceptions, not fine).** Don't conflate the two — saying "N skipped" when those were actually exceptions is misleading, and vice versa.

## What to surface

Keep the summary **under 25 lines**:

- Error and warning counts (with benign skip lines excluded from the error tally)
- Top 3–5 representative messages, prioritising exceptions, `ERROR`, `Traceback`, and non-2xx HTTP responses
- If the task `STOPPED` non-zero: the last ~20 lines before the container died (use `execute_log_insights_query` filtered to the task's log stream for sharper results)
- The skipped-vs-errored breakdown if both are non-zero
