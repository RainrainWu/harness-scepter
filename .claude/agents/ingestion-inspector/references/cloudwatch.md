# CloudWatch — Transport, Fallback & Time Handling

## MCP selection

| env | MCP server |
|---|---|
| staging | `mcp__cloudwatch-staging__*` |
| production | `mcp__cloudwatch-production__*` |

Always try the env-matched MCP first. Only fall back to the AWS CLI after the MCP call actually fails.

## Cross-account fallback

The CloudWatch MCPs are each scoped to one AWS account — and that account is often **not** the one hosting the log group you need. Backfill task logs and `es-ingestion-consumer` logs live in the document-pipeline / search-infra account, which the MCP frequently cannot reach.

**Failure symptoms:**
- `ResourceNotFoundException: Log group does not exist for account ID <id>`
- `UnrecognizedClientException: No account found for the given parameters`
- `describe_log_groups` returns only unrelated groups (landing pages, SageMaker, …) with no `es-ingestion-consumer` or `backfill-task` match

**When this happens, fall back to the AWS CLI** via `nine aws exec` (same auth path used for `describe-tasks`):

```bash
nine aws exec -a <staging|production> --role <role> -- \
  aws logs <subcommand> ... --region eu-west-1 --output json
```

CLI equivalents:
- **Read a specific log stream:** `aws logs filter-log-events --log-group-name <group> --log-stream-names <stream> --start-time <epoch_ms> --end-time <epoch_ms> --profile <env>-ro --region eu-west-1`. The backfill log group is in the same account as the `{env}-ro` profile — prefer this direct-profile path over `nine aws exec` for backfill logs. If the profile can't reach the account, wrap as `nine aws exec -a <env> --role <role> -- aws logs filter-log-events ...`.
- **Run a Logs Insights query:** `aws logs start-query --log-group-name <group> --start-time <epoch_s> --end-time <epoch_s> --query-string '...'` then poll `aws logs get-query-results --query-id <id>`.
- **Discover log groups:** `aws logs describe-log-groups --log-group-name-prefix <prefix> --region eu-west-1`.
- **SQS queue depth:** `aws sqs get-queue-url --queue-name <name>` then `aws sqs get-queue-attributes --queue-url <url> --attribute-names ApproximateNumberOfMessages ApproximateNumberOfMessagesNotVisible`.

**Always state which transport you used** in the report (e.g. `(via AWS CLI — cloudwatch-{env} MCP could not reach account {id})`). If both MCP and CLI fail, report both errors verbatim and stop.

## Time formats — don't mix these up

| Operation | Time unit |
|---|---|
| `filter-log-events` (`--start-time` / `--end-time`) | epoch **milliseconds** |
| `start-query` (`--start-time` / `--end-time`) | epoch **seconds** |
| CloudWatch MCP calls | ISO 8601 strings |

## Window anchoring

- **Ingestion-consumer:** anchor the analysis window at the **latest log entry**, not at `now`. Run a probe query (`fields @timestamp \| sort desc \| limit 1`) to find `last_log_ts`; use `[last_log_ts - window, last_log_ts]`. If the probe returns no rows, fall back to `[now - window, now]` and note it.
- **Log-summary (stopped task):** if `task_state=STOPPED` and `stopped_at` is known, use `[stopped_at - window, stopped_at]` — not `[now - window, now]`. A task stopped hours ago has zero activity in the recent window. State the chosen window explicitly at the top of the summary.
- If a chosen window returns zero log lines, say so and offer to widen — don't widen automatically.
