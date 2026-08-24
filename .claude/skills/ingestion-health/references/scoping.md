# Scoping — resolve the run before querying anything

**env**, **period** and **scheme** decide the whole run; settle all three before spawning the agent. **env** is a
flat choice of cluster; **period** carries the probe lookback, bucket and threshold arithmetic; **scheme** narrows
which errors count, and nothing else (§ 4).

## 1. Pre-parse `$ARGUMENTS`, then ask for the rest

Lowercase; take whatever is answered and ask only for the remainder, in **one** `AskUserQuestion` call of three
questions, four options each — skipped entirely when all three are known.

| Token | Sets |
|---|---|
| `staging` · `prod` · `production` | env |
| `1h` · `hour` · `now` | period = `1h` |
| `24h` · `day` · `today` · `yesterday` · `overnight` | period = `24h` |
| `72h` · `3d` · `weekend` | period = `72h` |
| `2w` · `2 weeks` · `fortnight` · `this week` · `trend` | period = `2w` |
| any bare `IngestionScheme` value | scheme, additive — several may appear |
| `all schemes` · `every scheme` | scheme = unfiltered |

Anything else time-shaped (`30m`, `6h`, `5d`) **snaps to the nearest tier** by log-scale distance, not absolute
difference (`6h` → `1h`, not `24h`; `5d` → `72h`). The header states it: `requested 5d, ran 72h tier`.

- **Env** — `staging` · `production`. No default: no safe guess between a test cluster and the live one.
- **Period** — the four tiers of § 2, each described by **the question it answers**, not its duration.
- **Scheme** (`multiSelect`) — `All schemes (Recommended)` · `primary` · `primary_private` · `primary_tenant`;
  **Other** takes any comma-separated subset of § 3. `All schemes` plus a named scheme resolves to unfiltered —
  say so rather than silently intersecting.

## 2. Period tiers

**Probe lookback** = how far back the latest-log probe searches; **bucket** = the granularity of the rate + burst
checks in [verdict.md](verdict.md), which owns the thresholds and the renderable tier caveats.

| Option shown | Pass as | Probe lookback | Bucket | Answers |
|---|---|---|---|---|
| Last 1 hour | `1h` | `24h` | 5 min | Is it healthy *right now*? |
| Last 24 hours | `24h` | `48h` | 1 hour | Did it survive the day? |
| Last 72 hours | `72h` | `7d` | 1 hour | Weekend / long-run check |
| Last 2 weeks | `2w` | `30d` | 6 hours | Trend + slow leaks |

**The lookback always exceeds its own tier** — the window anchors at the most recent log entry, so the probe must
*find* one first: a consumer quiet three days returns nothing to a 24h probe, falls back to `now`, and a `2w` check
is declared RED over a mostly healthy window. **The bucket widens with the window** because it feeds the burst
check — too fine times out, too coarse averages a spike away inside its own bucket.

## 3. The seven schemes

Authoritative source is `IngestionScheme` in `src/domain/type_agnostic_doc.py` — read it if this list disagrees.
`primary` · `primary_test` · `primary_private` · `primary_tenant` · `primary_tenant_test` ·
`experiment_chunking_baseline_minilm` · `experiment_chunking_baseline_jinav3`. Test and experiment schemes are
staging-local: keep them behind **Other** on a `production` run, and say so if the user picks one anyway.

## 4. What scheme narrows — and what it cannot

**Scheme filters the `errors` signal only.** `src/exceptions.py` binds `scheme=` on `SearchConfigurationError`,
`DocumentSearchError`, `ArtifactDownloadError`, `ArtifactUploadError` and siblings, so error lines carry
`attribute.scheme`. Nothing else has it — success markers log only `count`, the four queues are shared,
terminations and embedding events carry neither — so filtering those returns nothing rather than narrowing.

**The asymmetry must be rendered, not hidden** — [layout.md § 2](layout.md#2-page-frame) owns the header wording
and the `service-wide` badge. Errors whose typed exception never received a scheme count as `unattributed`, shown
rather than dropped. Scope-side edge cases live in [troubleshooting.md](troubleshooting.md).
