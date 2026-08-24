# AWS CLI Fallback & Time Handling

Log and metric reads go through the **SigNoz MCP** (see `ingestion-health/references/queries.md`). This file covers the AWS CLI fallback path and the time-unit traps that apply when you drop to the CLI.

## When to use the CLI

- SigNoz returns an error, or its ≤5-min metric lag matters for a live queue-depth snapshot.
- You need a raw log stream that SigNoz doesn't index.

Auth is via `nine aws exec` (same path as `describe-tasks` — see `aws-auth.md`):

```bash
nine aws exec -a <staging|production> --role <role> -- \
  aws logs <subcommand> ... --region eu-west-1 --output json
```

Use **literal** args only — no `${VAR}` / `$(…)` in the outer command.

CLI equivalents:
- **Read a specific log stream:** `aws logs filter-log-events --log-group-name <group> --log-stream-names <stream> --start-time <epoch_ms> --end-time <epoch_ms> --profile <env>-ro --region eu-west-1`. If the profile can't reach the account, wrap as `nine aws exec -a <env> --role <role> -- aws logs filter-log-events ...`.
- **Run a Logs Insights query:** `aws logs start-query --log-group-name <group> --start-time <epoch_s> --end-time <epoch_s> --query-string '...'` then poll `aws logs get-query-results --query-id <id>`.
- **Discover log groups:** `aws logs describe-log-groups --log-group-name-prefix <prefix> --region eu-west-1`.
- **SQS queue depth:** `aws sqs get-queue-url --queue-name <name>` then `aws sqs get-queue-attributes --queue-url <url> --attribute-names ApproximateNumberOfMessages ApproximateNumberOfMessagesNotVisible`.

**Always state which transport you used** in the report (e.g. `(via AWS CLI — SigNoz returned {error})`). If both SigNoz and the CLI fail, report both errors verbatim and stop.

## Time formats — don't mix these up

| Operation | Time unit |
|---|---|
| `filter-log-events` (`--start-time` / `--end-time`) | epoch **milliseconds** |
| `start-query` (`--start-time` / `--end-time`) | epoch **seconds** |
| SigNoz MCP calls | epoch **milliseconds** |

## Window anchoring

- **Ingestion-consumer:** anchor the analysis window at the **latest log entry**, not at `now`. Run a probe query (`fields @timestamp \| sort desc \| limit 1`) to find `last_log_ts`; use `[last_log_ts - window, last_log_ts]`. If the probe returns no rows, fall back to `[now - window, now]` and note it.
- **Scale the probe's own lookback to the window tier** — `1h`→`24h`, `24h`→`48h`, `72h`→`7d`, `2w`→`30d`. A fixed 24h probe wrongly declares a `2w` run dead after a three-day quiet spell.
- **Report the anchor gap.** When `now - last_log_ts` exceeds one bucket, state it — a long window ending four days ago is not the same health claim as one ending now.
- If a chosen window returns zero log lines, say so and offer to widen — don't widen automatically.
