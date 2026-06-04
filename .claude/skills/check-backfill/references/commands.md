# Commands reference — check-backfill

Exact shell invocations for each step in `SKILL.md`. The skill's logic lives in `SKILL.md`; this file is the "how to actually call it" lookup.

Repo: `9fin/document-extraction`. Workflow file: `.github/workflows/run_backfill.yml`. Region: `eu-west-1`.

**`nine` role by env** — substitute `<role>` in every command below: `power-access` for **staging**, `ddep-team-chat-retrieval` for **production** (`power-access` is invalid in the prod account).

## Step 2 — List recent runs

```bash
gh run list \
  --repo 9fin/document-extraction \
  --workflow=run_backfill.yml \
  --limit 20 \
  --json databaseId,status,conclusion,createdAt,startedAt,updatedAt,headBranch,event,url
```

Returns newest-first. Does **not** expose the `environment` input — Step 3 inspects each run's jobs to recover it.

If 20 isn't enough, page out to 50:

```bash
gh run list --repo 9fin/document-extraction --workflow=run_backfill.yml --limit 50 --json …
```

## Step 3 — Identify the env of a specific run

The workflow has two mutually-exclusive AWS-creds steps gated on `inputs.environment`:

- `AWS staging credentials` — runs only when env = `staging`
- `AWS production credentials` — runs only when env = `production`

The run's env is whichever creds step has `conclusion != "skipped"`.

```bash
gh api repos/9fin/document-extraction/actions/runs/<run_id>/jobs \
  --jq '.jobs[0].steps[] | select(.name | test("AWS (staging|production) credentials")) | {name, conclusion}'
```

Pick up `triggering_actor` + `run_started_at` in one extra call (Step 4 report needs them):

```bash
gh api repos/9fin/document-extraction/actions/runs/<run_id> \
  --jq '{triggering_actor: .triggering_actor.login, run_started_at, run_attempt}'
```

## Step 5 — Extract the ECS task ARN from workflow logs

The `Run backfill task` step runs `python run_backfill.py`, which calls `ECS_CLIENT.run_task(...)` and pretty-prints the response. `gh run view --log` prefixes each line with a timestamp but the ARN is still greppable:

```bash
gh run view <run_id> --repo 9fin/document-extraction --log 2>/dev/null \
  | grep -oE 'arn:aws:ecs:eu-west-1:[0-9]+:task/[A-Za-z0-9_-]+/[a-f0-9]+' \
  | head -1
```

ARN shape: `arn:aws:ecs:eu-west-1:<account>:task/<cluster>/<task-id>`. Sanity-check the `<cluster>` segment matches the env (`staging-fargate-eu-west-1` for staging, `prod-fargate-eu-west-1` for prod).

If `grep` returns nothing the run likely never reached `run_task` — check the workflow log for a Python traceback from `run_backfill.py`.

## Step 5 — Describe the ECS task

```bash
nine aws exec -a <staging|production> --role <role> -- \
  aws ecs describe-tasks \
    --cluster <cluster> \
    --tasks <task-id> \
    --region eu-west-1 \
    --query 'tasks[0].{lastStatus:lastStatus,desiredStatus:desiredStatus,startedAt:startedAt,stoppedAt:stoppedAt,stoppedReason:stoppedReason,taskDefinitionArn:taskDefinitionArn,exitCode:containers[0].exitCode,command:overrides.containerOverrides[0].command,environment:overrides.containerOverrides[0].environment}' \
    --output json
```

Expected `lastStatus` values: `PROVISIONING`, `PENDING`, `RUNNING`, `DEACTIVATING`, `STOPPING`, `DEPROVISIONING`, `STOPPED`.

For `STOPPED`: `exitCode == 0` is clean; non-zero means the container failed (`stoppedReason` usually explains).

### Extracting the target object type (from the workflow run log)

Source the target object from `gh run view --log` — the **same** log you pulled the ARN from, one fetch — **not** from `describe-tasks`. The `Run backfill task` step prints both the parsed args dict and the resolved CLI command, and the run log survives long after the ECS task ages out of `describe-tasks` (the `MISSING` case), so the `target:` line stays populated even for old runs.

```bash
# Preferred — the args dict carries target + limit + flags in one line:
gh run view <run_id> --repo 9fin/document-extraction --log 2>/dev/null \
  | grep -oE "\{'target_objects': '[^}]+\}" | head -1
# e.g. {'target_objects': 'PDF', 'environment': 'staging', 'limit': '1000', 'include_private': False, 'all': False, 'only_missing': False}

# Fallback — the resolved command run_backfill.py launched the task with:
gh run view <run_id> --repo 9fin/document-extraction --log 2>/dev/null \
  | grep -oE "Running task with command: \[[^]]+\]" | head -1
# e.g. Running task with command: ['python', '-u', 'task_backfill.py', '--target-objects', 'PDF', '--limit', '1000']
```

Pull from the match:

- `target_objects` → the value reported as `target` (e.g. `PDF`, `Article`, `SEC filing`, `Transcript`, `Financial`).
- `limit` → show as `· limit: <n>` on the target line.
- `--mode` (reindex task only) → `REINDEX` | `SYNC` | `DELETE_ONLY` | `UPDATE_ONLY`, shown as `· mode: <…>`.

`describe-tasks`' `overrides.containerOverrides[0].command` is only a secondary confirmation when the task is still alive — the run log is authoritative and always available. If neither the dict nor the command line is in the log, report `target: unknown` — don't guess.

> ECS retains stopped task descriptions for ~1 hour. Older tasks return an empty `tasks` array and a `failures` entry with `reason: MISSING` — see `troubleshooting.md`.

## Step 5 — Resolve the log group + stream from the task definition

```bash
nine aws exec -a <staging|production> --role <role> -- \
  aws ecs describe-task-definition \
    --task-definition backfill-task \
    --region eu-west-1 \
    --query 'taskDefinition.containerDefinitions[0].logConfiguration.options' \
    --output json
```

Yields `awslogs-group`, `awslogs-stream-prefix`, `awslogs-region`. The exact log stream for this task is:

```text
<awslogs-stream-prefix>/backfill-task/<task-id>
```

(Container name is always `backfill-task`.)

## Verdict sentences (Step 5 wrap-up)

After printing the ECS block, emit **one** verdict sentence combining the workflow + task state:

| Workflow | Task state | Sentence |
| --- | --- | --- |
| success | `RUNNING` | "Latest {env} backfill is running — workflow handed off cleanly, container is alive." |
| success | `STOPPED` exit 0 | "Latest {env} backfill ran clean (workflow + ECS task both succeeded)." |
| success | `STOPPED` non-zero | "Latest {env} backfill **container failed** (exitCode {n}) — say 'why' to summarize the log stream." |
| success | `MISSING` / aged out | "Latest {env} backfill task is no longer in the ECS history (stopped >1h ago) — say 'why' to pull the CloudWatch log stream directly." |
| success | `PROVISIONING`/`PENDING` | "Latest {env} backfill task is still spinning up — re-run `/check-backfill {env}` in a minute." |
| failure (before launching) | — | "Latest {env} backfill workflow **failed** before launching the ECS task — say 'why' to pull the failed step logs (`gh run view {run_id} --repo 9fin/document-extraction --log-failed`)." |
| cancelled (before launching) | — | "Latest {env} backfill workflow was cancelled before launching the ECS task." |

## Report templates

Render both blocks as **Markdown tables** — they read more cleanly than bullet lists. Omit rows marked "omit if …" entirely rather than printing `n/a`, except where a row is explicitly `n/a`-valued.

### Workflow status block

```markdown
## Run Backfill Task — <env>

| Field | Value |
|---|---|
| Status | <completed \| in_progress \| queued> |
| Conclusion | <✅ success \| ❌ failure \| cancelled \| n/a (still running)> |
| Triggered by | <actor> (`<headBranch>`) |
| Started | <run_started_at, ISO> (~<duration> ago) |
| Duration | <updatedAt - run_started_at, in s/m> |
| Run | [<run_id>](<html_url>) |
```

Omit the `Duration` row while the run is still in progress. Prefix the conclusion with ✅ for success, ❌ for failure.

### ECS task block

```markdown
## ECS task

| Field | Value |
|---|---|
| Task ARN | `arn:aws:ecs:eu-west-1:<account>:task/<cluster>/<task-id>` |
| Target | <PDF \| Article \| SEC filing \| Transcript \| Financial \| …>[ · limit: <n>][ · mode: <REINDEX \| SYNC \| DELETE_ONLY \| UPDATE_ONLY>] |
| lastStatus | <RUNNING \| STOPPED \| …> (desired: <RUNNING \| STOPPED>) |
| exitCode | <int \| n/a> |
| stoppedReason | <reason> |
| startedAt | <ISO> |
| stoppedAt | <ISO \| "—"> |
| Log group | `<awslogs-group>` |
| Log stream | `<awslogs-stream-prefix>/backfill-task/<task-id>` |
```

Include the `exitCode` and `stoppedReason` rows only when the task is `STOPPED`; drop them otherwise. The `Target` row surfaces what the task is actually backfilling (parsed from the **workflow run log** — see the "Extracting the target object type" section above). Include `· limit: <n>` when present, and the `· mode: ...` suffix only when the command indicates a reindex task. Because it's sourced from the run log (not `describe-tasks`), the target stays available even when the ECS task has aged out (`MISSING`); print `Target: unknown` only if the run log has neither the args dict nor the command line.

After the table, emit the **one** verdict sentence (see "Verdict sentences" above) as a normal line, not a table row.
