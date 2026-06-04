# Troubleshooting — check-backfill

Edge cases and recovery paths. Each entry is keyed on the symptom you'll see while running the skill.

## `gh` not authenticated

The first `gh` command returns a clear auth error. Surface it verbatim and suggest `gh auth login`. Stop.

## No `Run Backfill Task` runs at all

Either the workflow has never run for this env or it's been renamed. Say so — don't guess at another workflow file. Stop.

If 20 runs gave no match, page out to 50 (see `commands.md`). After 50 still nothing: report `no "Run Backfill Task" runs found for {env} in the last 50 attempts` and stop.

## Ambiguous env on a run

Both `AWS staging credentials` and `AWS production credentials` resolved to `success`, or both are `skipped`. The workflow was edited.

Report the raw step conclusions and the run URL, and stop — **don't fabricate an env**.

## `nine` not installed / not authenticated

Surface the error verbatim. You can still continue to Step 6:

- If `describe-tasks` failed: skip the lastStatus / exitCode portion of the report. Note "ECS describe-tasks unavailable".
- If `describe-task-definition` failed: fall back to the default `awslogs-group` of `/ecs/backfill-task` and **flag that you're guessing**.

## No task ARN found in workflow logs

The `Run backfill task` step never reached `run_task` — usually a Python error in `run_backfill.py`. Skip Step 5 (ECS) and recommend:

```bash
gh run view <run_id> --repo 9fin/document-extraction --log-failed
```

## ECS task already aged out

`describe-tasks` returns an empty `tasks` array with a `failures` entry whose `reason` is `MISSING`. ECS retains stopped task descriptions for ~1 hour.

What to do:

1. Note this in the report (`lastStatus: aged out (>1h)`).
2. Rely on `describe-task-definition` for the log group — the log stream name is still constructable from `<awslogs-stream-prefix>/backfill-task/<task-id>`.
3. The verdict sentence is "Latest {env} backfill task is no longer in the ECS history (stopped >1h ago) — say 'why' to pull the CloudWatch log stream directly."

## CloudWatch MCP can't reach the log group's account (log-summary mode)

The most common log-summary failure: the env-matched CloudWatch MCP throws `ResourceNotFoundException: Log group does not exist for account ID <id>` or `UnrecognizedClientException: No account found for the given parameters`. The backfill log group lives in the document-pipeline account, which the MCP isn't scoped to.

This is **not** a dead end. The subagent falls back to the AWS CLI via `nine aws exec -a <env> --role <role> -- aws logs filter-log-events …` (same auth path that already works for `describe-tasks`), where `<role>` is `power-access` for staging or `ddep-team-chat-retrieval` for production. See `log-summary.md` → "Cross-account fallback". Only treat the summary as failed if **both** the MCP and the `nine` CLI fail.

## CloudWatch MCP returns nothing for the default 1h window

Task stopped more than an hour ago and the user opted into a summary anyway. Mention that the default window is empty and offer to widen to the task's lifetime (`startedAt - 5m` → `stoppedAt + 5m`). Don't widen automatically. (If the window looks empty *and* you only tried the MCP, rule out the wrong-account case above first — an MCP-invisible group reads as "empty" too.)
