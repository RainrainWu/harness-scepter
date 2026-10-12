---
name: arize-phoenix-ecs-scaling-facts
description: Why resizing the chat-retrieval evaluation Fargate tasks does not scale Phoenix linearly — target-tracking measured as a percentage of task size turns a scale-up into a scale-in, and Phoenix is one uvicorn process with a fixed per-task DB pool.
metadata:
  type: reference
  repo: chat-retrieval
---

Two ceilings sit outside this repo, so neither shows up in a `terraform/evaluation` diff review.
Both are load-bearing for any `task_cpu` / `task_memory` change.

**A task-size bump can scale the service *in*.** `tfm-aws-ecs-app`'s
`default_autoscaling_policies` are target-tracking at **75% CPU and 75% memory, measured as a
percentage of task size**. Doubling task size halves reported utilisation for identical load, and
the service scales in after the 300s cooldown down to `service_autoscaling_capacity_min`.
Aggregate capacity is conserved, not increased — only the floor and ceiling (min/max × new size)
move. So a task-size bump only helps a **per-task** bottleneck (OOM, one heavy query, per-task
concurrency); an aggregate-throughput problem needs `service_autoscaling_capacity_max` raised
instead. The module's deepmerge preserves container-level `cpu`/`memory`, and with a single
container it gets the whole task. Rest of the module contract:
[[tfm-aws-ecs-app-v3-dns-and-alarm-contract]].

**Arize Phoenix has no worker knob** (checked at `arize-phoenix-v14.1.0`).
`server/cli/commands/serve.py` builds one `uvicorn.Config`/`Server` and calls `server.run()` —
single process, single event loop, no `workers` argument and no `PHOENIX_*_WORKERS` env var. Extra
vCPU is only reachable by GIL-releasing threads (asyncpg, protobuf, Starlette threadpool,
background span inserters), so CPU scaling is strongly sub-linear; the **memory** half of a resize
is the part that reliably pays off.

**DB connections are a function of task count, never task size.** `db/engines.py` calls
`create_async_engine` with no `pool_size`/`max_overflow`, so every task gets the SQLAlchemy
defaults of 5 + 10 = 15 connections — and a second identical engine when
`PHOENIX_SQL_DATABASE_READ_REPLICA_URL` is set, i.e. **30 per task, fixed**. RDS ceiling for the
math: `max_connections = LEAST({DBInstanceClassMemory/9531392}, 5000)`, so `db.t4g.medium` (4 GiB)
is roughly 450.
