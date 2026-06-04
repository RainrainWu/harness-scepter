# Log summarization reference — check-backfill

Consult this **only after** the user has opted into a log summary (Step 6 in `SKILL.md`). Goal: produce a focused, accurate summary that doesn't misclassify benign skip lines as failures.

## How to call

Use the env-matching CloudWatch MCP server:

- staging → `mcp__cloudwatch-staging__analyze_log_group`
- production → `mcp__cloudwatch-production__analyze_log_group`

Pass the `awslogs-group` resolved in Step 5. **Default time range: `now - 1h` → `now`.** Widen only if the user explicitly asked about the whole task lifetime *and* the task `stoppedAt` is more than 1h in the past — then use `startedAt - 5m` → `stoppedAt + 5m`.

For sharper results on a failed run, follow up with `execute_log_insights_query` filtered to the specific log stream `<awslogs-stream-prefix>/backfill-task/<task-id>`.

## Cross-account fallback — when the MCP can't reach the log group

The backfill log group (`/aws/ecs/document-pipeline-queue/backfill-task`) lives in the document-pipeline account, which the env-matched CloudWatch MCP often **cannot** reach. Symptoms:

- `ResourceNotFoundException: Log group does not exist for account ID <id>`
- `UnrecognizedClientException: No account found for the given parameters`

When the MCP call fails this way, **don't stop** — re-run the same read via the AWS CLI through `nine`, which authenticates to the correct account (the same wrapper `commands.md` uses for `describe-tasks`, which works). Substitute `<role>` by env: `power-access` for **staging**, `ddep-team-chat-retrieval` for **production** (`power-access` is invalid in the prod account):

```bash
nine aws exec -a <staging|production> --role <role> -- \
  aws logs filter-log-events \
    --log-group-name <awslogs-group> \
    --log-stream-names <awslogs-stream-prefix>/backfill-task/<task-id> \
    --start-time <start_epoch_ms> --end-time <end_epoch_ms> \
    --region eu-west-1 \
    --output json
```

`filter-log-events` times are **epoch milliseconds** (multiply Unix seconds by 1000). For the STOPPED case, anchor the window at `stoppedAt`: `start = (stoppedAt - window)` , `end = stoppedAt`.

For counting over a large window without dragging back every line, use a Logs Insights query via CLI instead (times here are **epoch seconds**):

```bash
nine aws exec -a <env> --role <role> -- \
  aws logs start-query \
    --log-group-name <awslogs-group> \
    --start-time <start_epoch_s> --end-time <end_epoch_s> \
    --query-string 'fields @timestamp, @message | filter @message like /Error|Traceback|ERROR|Exception/ | sort @timestamp desc | limit 50' \
    --region eu-west-1
# then poll until status = Complete:
nine aws exec -a <env> --role <role> -- \
  aws logs get-query-results --query-id <id> --region eu-west-1
```

The benign-skip taxonomy and real-failure patterns below apply identically — only the transport changes. **Note in the summary which transport you used** (e.g. append `(via AWS CLI — cloudwatch-<env> MCP could not reach the account)` to the window line). Only report failure if **both** the MCP and the `nine` CLI fail.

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

Keep the summary **under 25 lines** and render it as **Markdown tables** (they read more cleanly than bullet lists). Use this shape:

```markdown
## Log summary

| Field | Value |
|---|---|
| Window | <start ISO> → <end ISO> (<anchor note, e.g. "first hour, per prompt anchor">) |
| Full stream span | <first ISO> → <last ISO> (<N> min) |
| Target | <target + flags> |
| Run | <version> on `<branch>` (<short_sha>) |
| Queue | `<queue name>` (acct <account>) |
| Transport | <CloudWatch MCP \| AWS CLI — MCP could not reach the account> |

### Totals

| Metric | Count |
|---|---|
| SQS messages enqueued | <N> |
| Skipped docs | <M> (<why — filter criteria, or "none applied">) |
| Real errors (Error determining / processing / Traceback / ERROR) | <K> |
```

Then, below the tables:

- **Top 3–5 representative messages**, prioritising exceptions, `ERROR`, `Traceback`, and non-2xx HTTP responses — as a short bullet list or, if the task `STOPPED` non-zero, the last ~20 lines before the container died (use `execute_log_insights_query` filtered to the task's log stream for sharper results).
- A one-line **log-character** note describing the dominant log pattern.
- A blockquote **verdict**: `> ### ✅ Verdict: clean run` (or `> ### ❌ Verdict: …`) followed by the one-sentence wrap-up.

Drop the `Transport` row unless you fell back to the AWS CLI. Drop the `Skipped docs` / `Real errors` rows only if genuinely inapplicable — otherwise show `0`. Keep the skipped-vs-errored distinction explicit; never fold exceptions into the skip count.
