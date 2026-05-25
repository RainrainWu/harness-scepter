# Commands reference — check-backfill

Exact shell invocations for each step in `SKILL.md`. The skill's logic lives in `SKILL.md`; this file is the "how to actually call it" lookup.

Repo: `9fin/document-extraction`. Workflow file: `.github/workflows/run_backfill.yml`. Region: `eu-west-1`.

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
nine aws exec -a <staging|production> --role power-access -- \
  aws ecs describe-tasks \
    --cluster <cluster> \
    --tasks <task-id> \
    --region eu-west-1 \
    --query 'tasks[0].{lastStatus:lastStatus,desiredStatus:desiredStatus,startedAt:startedAt,stoppedAt:stoppedAt,stoppedReason:stoppedReason,taskDefinitionArn:taskDefinitionArn,exitCode:containers[0].exitCode,command:overrides.containerOverrides[0].command,environment:overrides.containerOverrides[0].environment}' \
    --output json
```

Expected `lastStatus` values: `PROVISIONING`, `PENDING`, `RUNNING`, `DEACTIVATING`, `STOPPING`, `DEPROVISIONING`, `STOPPED`.

For `STOPPED`: `exitCode == 0` is clean; non-zero means the container failed (`stoppedReason` usually explains).

### Extracting the target object type

The `command` array in the response is the actual CLI invocation `run_backfill.py` was launched with — e.g. `["python", "run_backfill.py", "--target-objects", "Article", "--mode", "REINDEX", ...]`. Parse it to surface what the task is/was actually backfilling:

- `--target-objects` → `Article` | `SEC filing` | `Transcript` | `Financial` (the value reported as `target`)
- `--mode` (reindex task only) → `REINDEX` | `SYNC` | `DELETE_ONLY` | `UPDATE_ONLY`

If the flag isn't in `command`, check `environment` for a matching key (e.g. `TARGET_OBJECTS`, `DOCUMENT_TYPE`). If still nothing, report `target: unknown` — don't guess.

> ECS retains stopped task descriptions for ~1 hour. Older tasks return an empty `tasks` array and a `failures` entry with `reason: MISSING` — see `troubleshooting.md`.

## Step 5 — Resolve the log group + stream from the task definition

```bash
nine aws exec -a <staging|production> --role power-access -- \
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

### Workflow status block

```text
### Run Backfill Task — <env> — latest run

- status: <completed | in_progress | queued>
- conclusion: <success | failure | cancelled | n/a (still running)>
- triggered by: <actor> on branch `<headBranch>`
- started: <run_started_at, ISO>  (~<duration> ago)
- duration: <updatedAt - run_started_at, in s/m>   # omit if still running
- url: <html_url>
```

### ECS task block

```text
### ECS task

- task: `arn:aws:ecs:eu-west-1:<account>:task/<cluster>/<task-id>`
- target: <Article | SEC filing | Transcript | Financial | …>[ · mode: <REINDEX | SYNC | DELETE_ONLY | UPDATE_ONLY>]
- lastStatus: <RUNNING | STOPPED | …> (desired: <RUNNING | STOPPED>)
- exitCode: <int | n/a>                  # if STOPPED
- stoppedReason: <reason>                # omit if not STOPPED
- startedAt: <ISO> · stoppedAt: <ISO | "—">
- log group: `<awslogs-group>`
- log stream: `<awslogs-stream-prefix>/backfill-task/<task-id>`
```

The `target` line surfaces what the task is actually backfilling (parsed from `overrides.containerOverrides[0].command` — see the "Extracting the target object type" section above). Include the `· mode: ...` suffix only when the command indicates a reindex task. If the target can't be determined (task aged out, command empty), print `target: unknown`.
