---
name: arize-phoenix-ecs-scaling-facts
description: Why resizing the chat-retrieval terraform/evaluation Fargate tasks does not scale Phoenix linearly - target-tracking measured as a percentage of task size turns a scale-up into a scale-in, and Phoenix itself is one uvicorn process with a fixed per-task DB pool.
metadata:
  type: reference
  repo: chat-retrieval
---

Two ceilings sit outside this repo, so neither shows up in a `terraform/evaluation` diff review
unless you go and fetch them. Both are load-bearing for any `task_cpu` / `task_memory` change.

**A task-size bump can scale the service *in*.** `tfm-aws-ecs-app`'s
`default_autoscaling_policies` are target-tracking at **75% CPU and 75% memory, measured as a
percentage of task size**. Doubling task size therefore halves reported utilisation for identical
load, and the service scales in after the 300s cooldown, down to
`service_autoscaling_capacity_min`. Aggregate capacity is conserved, not increased — only the floor
and ceiling (min/max tasks × new size) move. So a task-size bump only helps a **per-task**
bottleneck (OOM, one heavy query, per-task concurrency); an aggregate-throughput problem needs
`service_autoscaling_capacity_max` raised instead. The module's deepmerge preserves container-level
`cpu`/`memory`, and with a single container it gets the whole task.

For the rest of the module's contract — DNS, the 80% CW util alarms, deployment defaults,
`desired_count = capacity_min` — see [[tfm-aws-ecs-app-v3-dns-and-alarm-contract]].

**Arize Phoenix (checked at `arize-phoenix-v14.1.0`) has no worker knob.**
`server/cli/commands/serve.py` builds one `uvicorn.Config`/`Server` and calls `server.run()` —
single process, single event loop, no `workers` argument and no `PHOENIX_*_WORKERS` env var in
`config.py`. Extra vCPU is only reachable by GIL-releasing threads (asyncpg, protobuf, Starlette
threadpool, background span inserters), so CPU scaling is strongly sub-linear; the *memory* half of
a resize is the part that reliably pays off.

`db/engines.py` calls `create_async_engine` with **no `pool_size`/`max_overflow`**, so every task
gets the SQLAlchemy defaults of 5 + 10 = 15 connections, and a second identical engine when
`PHOENIX_SQL_DATABASE_READ_REPLICA_URL` is set — **30 per task, fixed, independent of core count**.
DB-connection pressure is therefore a function of task *count*, never task size.

RDS ceiling for the math: `max_connections = LEAST({DBInstanceClassMemory/9531392}, 5000)`, so
`db.t4g.medium` (4 GiB) is roughly 450.
