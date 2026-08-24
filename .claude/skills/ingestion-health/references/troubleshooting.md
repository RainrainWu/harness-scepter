# Troubleshooting and edge cases

Everything that needs a judgement call rather than a retry. Query recipes are in [queries.md](queries.md), scope
resolution in [scoping.md](scoping.md).

## Scope

- **Two env tokens** (`staging and prod`) — one env per run. Ask which, or run the first and offer the second.
- **Period beyond SigNoz retention** — report the window actually covered, not the one requested, and say which.
- **A scheme with zero errors** — a result, not an empty state: "no errors attributed to `<scheme>`".
- **Zero log lines in the window** — say so and offer to widen; never widen automatically, since the verdict is RED
  by definition and quietly changing the window hides that.

## Queries and publishing

- **Logs empty but the queues are moving.** Suspect the OTel gateway, not the consumer — the queue series is the
  only cross-check left now that task counts aren't read. Backlog draining with zero log lines ⇒ flag
  `log-ship gap suspected`; don't call the consumer degraded.
- **`service.name` returns no data.** Logs use underscores (`es_ingestion_consumer`), metrics use hyphens
  (`ServiceName = es-ingestion-consumer`). Two conventions, one service.
- **`deployment.environment` returns no rows for `production`.** This SigNoz workspace stores `prod`. Probe once,
  then use whichever value returns rows, and note it in the artifact footer.
- **A `72h`/`2w` aggregate times out.** Re-run one bucket coarser (1h → 6h → 24h), record it in `meta.degraded`,
  and let the artifact name it. The rate survives; the burst loses resolution.
- **A size-rejected publish.** The 16 MB cap, almost always `errors.series` on a `2w` run. Tighten to
  [layout.md § 3](layout.md#3-the-four-sections-in-this-order)'s truncation — 10 rows plus a `… N more buckets`
  row — rather than dropping a section.
- **Subagent errors.** Relay verbatim; don't retry. A per-section `error` key is not a run failure: render that
  section with its error and publish the rest.
