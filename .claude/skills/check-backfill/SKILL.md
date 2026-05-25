---
name: check-backfill
description: Check the most recent "Run Backfill Task" GitHub Actions run in `document-extraction` for a given environment (staging or production). Delegates the workflow + ECS lookup to a background subagent; reports the task ARN + lastStatus + log group when it finishes, then offers a log summary. Triggers when the user runs `/check-backfill`, or asks something like "did the backfill run succeed", "what's the latest backfill status", "is the backfill workflow OK".
allowed-tools:
  - Agent
  - AskUserQuestion
  - Bash(gh api repos/9fin/document-extraction/actions/runs/*)
  - Bash(gh run list:*)
  - Bash(gh run view:*)
  - Bash(nine aws exec:*)
  - mcp__cloudwatch-production__analyze_log_group
  - mcp__cloudwatch-production__execute_log_insights_query
  - mcp__cloudwatch-production__get_logs_insight_query_results
  - mcp__cloudwatch-staging__analyze_log_group
  - mcp__cloudwatch-staging__execute_log_insights_query
  - mcp__cloudwatch-staging__get_logs_insight_query_results
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 3.0.0
  category: ops
  tags: [github-actions, document-extraction, backfill, ci, ecs, cloudwatch]
---

# Check Backfill

## Purpose

Answer "did the latest `Run Backfill Task` workflow finish OK, and what is the ECS task it spawned doing?" for one environment. Read-only.

The workflow only *kicks off* a Fargate task (`ECS_CLIENT.run_task` in `pipeline/v2/services/backfill/run_backfill.py`) — a green workflow run does **not** mean the backfill itself succeeded. The container runs after the workflow exits, so the real work lives in CloudWatch.

Workflow file: `~/Repositories/9fin/document-extraction/.github/workflows/run_backfill.yml`.

## Critical rules

1. **Delegate the heavy lifting to the `ingestion-inspector` agent.** Main thread resolves the env, spawns `ingestion-inspector` (backfill mode) with `run_in_background: true`, then ends its turn. The agent walks the gh + AWS lookups; the main thread relays its report when the agent completes.
2. **Report ARN + status FIRST.** When the subagent's report lands, relay it before asking anything.
3. **Ask before reading log contents.** Don't read CloudWatch log contents (`analyze_log_group` / `execute_log_insights_query` / `get_logs_insight_query_results`) until the user opts in via the Step 4 `AskUserQuestion`. The opt-in spawns a separate `ingestion-inspector` invocation in **log-summary mode** — that's where log reading happens. Backfill mode never reads log contents; resolving the log group *name* via `describe-task-definition` is metadata, that's fine.
4. **Default log window = last 1 hour.** Widen only when the user explicitly asks about the full task lifetime.
5. **Mind the skipped-document edge case.** Backfill `INFO`-level `Skipping ...` lines are expected behavior, not failures — see `references/log-summary.md` before counting errors.

## Known config

(from `pipeline/v2/services/backfill/config.py`)

- Task definition family + container name: `backfill-task`
- Staging cluster: `staging-fargate-eu-west-1` (account `422697756335`)
- Production cluster: `prod-fargate-eu-west-1` (account `120164740782`)
- Region: `eu-west-1`

## Instructions

### Step 1 (main thread): Resolve env

Parse `$ARGUMENTS` (lowercased): `staging` → `staging`; `prod` / `production` → `production`.

If neither token is present, call `AskUserQuestion` once with options `[staging, production]`. There is no sensible default.

### Step 2 (main thread): Spawn the background subagent

Call the `Agent` tool with:

- `subagent_type: ingestion-inspector`
- `run_in_background: true`
- `description`: `Check {env} backfill status`
- `prompt`: `Run check-backfill mode for env={env}.`

The `ingestion-inspector` agent's system prompt already covers the file reads, the task list, and the constraints — you don't need to repeat them in the spawn prompt. The agent will return the workflow status block, the ECS task block, and the verdict sentence.

After spawning, send one short message to the user: `Kicked off background check for {env} backfill — I'll relay the report when it lands.` Then end the turn.

### Step 3 (main thread, on subagent completion): Relay the report

When the harness notifies you the background subagent has finished, relay its return message **verbatim**. Don't reformat or summarize — the agent's output is already the report.

### Step 4 (main thread): Ask before summarizing logs

Call `AskUserQuestion` once:

```yaml
question: Summarize recent activity in this task's CloudWatch log stream? (default window: last 1 hour)
options:
  - Yes — summarize the last hour
  - No — that's enough
```

If the user answers **no** (or anything else), stop without follow-ups.

### Step 5 (main thread, only if user said yes): Spawn the log-summary subagent

Spawn the `ingestion-inspector` agent again, in **log-summary mode**. Pull `log_group` and `log_stream` from the ECS task block the agent returned in Step 3 — they're in the relayed report.

Call the `Agent` tool with:

- `subagent_type: ingestion-inspector`
- `run_in_background: true`
- `description`: `Summarize {env} backfill logs`
- `prompt`: `Run log-summary mode for env={env}, log_group={awslogs-group}, log_stream={awslogs-stream-prefix}/backfill-task/{task-id}, window=1h, task_state={lastStatus}[, stopped_at={stoppedAt ISO}].`

Pull `lastStatus` and `stoppedAt` from the ECS task block. Include `stopped_at` only when `lastStatus=STOPPED`. The agent uses these to anchor the window correctly — for a stopped task it summarizes the last hour **before** `stoppedAt` (not the last hour from now).

If the user explicitly asked for a wider window (e.g. "summarize the whole run"), substitute that into the prompt as `window={value}`.

After spawning, send one short message: `Kicked off background log summary for {env} backfill — I'll relay it when it lands.` Then end the turn.

### Step 6 (main thread, on log-summary subagent completion): Relay the summary

When the log-summary subagent finishes, relay its return message verbatim. Don't reformat or annotate.

## Troubleshooting

See `references/troubleshooting.md` for: `gh` not authenticated, no runs found, ambiguous env on a run, `nine` not installed, no task ARN in workflow logs, ECS task aged out, empty CloudWatch results.

The subagent is responsible for handling Step 2–4 edge cases. If it returns an error in its report, relay that verbatim — don't retry from the main thread.
