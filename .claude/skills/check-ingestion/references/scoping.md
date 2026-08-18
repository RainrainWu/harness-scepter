# Scoping — resolve the run before querying anything

**env** and **period** decide the whole run. Settle both before spawning the agent; never guess an env, never run two
in one go, never invent a fifth period. They differ on purpose: **env** picks *which* service to look at, a flat
choice; **period** picks *how the signals are judged*, carrying the probe lookback, the bucket, and the threshold
arithmetic — changing it changes the query plan, not just a time range.

## 1. Pre-parse `$ARGUMENTS`

Lowercase, take whatever is answered, ask only for the rest.

| Token | Sets |
|---|---|
| `staging` | env = `staging` |
| `prod` · `production` | env = `production` |
| `1h` · `hour` · `now` · `right now` | period = `1h` |
| `24h` · `day` · `today` · `yesterday` · `overnight` | period = `24h` |
| `72h` · `3d` · `weekend` · `long weekend` | period = `72h` |
| `2w` · `2 weeks` · `fortnight` · `this week` · `trend` | period = `2w` |

Anything else time-shaped (`30m`, `6h`, `5d`) **snaps to the nearest tier** by log-scale distance, not absolute
difference (`6h` → `1h`, not `24h`; `5d` → `72h`). The header states it: `requested 5d, ran 72h tier`.

## 2. Ask what's left

One `AskUserQuestion` call, at most two questions, four options each — so it always fits. Drop whichever the
pre-parse answered; skip the call entirely when both are known.

- **Env** — `staging` · `production`. No default: there is no safe guess between a test cluster and the live one.
- **Period** — `Last 1 hour (Recommended)` · `Last 24 hours` · `Last 72 hours` · `Last 2 weeks`. Describe each by
  the *question it answers* below, not its duration — the real choice is "is it broken now" vs. "has it drifted".

## 3. Period tiers

**Probe lookback** is how far back the latest-log probe searches before giving up; **bucket** is the granularity of the rate + burst checks in [visualisation.md](visualisation.md#rates-and-bursts-never-raw-counts).

| Option shown | Pass as | Probe lookback | Bucket | Answers |
|---|---|---|---|---|
| Last 1 hour | `1h` | `24h` | 5 min | Is it healthy *right now*? |
| Last 24 hours | `24h` | `48h` | 1 hour | Did it survive the day? |
| Last 72 hours | `72h` | `7d` | 1 hour | Weekend / long-run check |
| Last 2 weeks | `2w` | `30d` | 6 hours | Trend + slow leaks |

**The lookback always exceeds its own tier** because the window is anchored at the most recent log entry, so the
probe must *find* one first: a consumer quiet three days returns nothing to a 24h probe, the run falls back to
`now`, and a `2w` check is declared RED over a window that was mostly healthy. **The bucket widens with the window**
because it feeds the burst check — too fine and the aggregate times out; too coarse and a spike averages away inside
its own bucket. A 6h bucket over 2 weeks is 56 points, enough to see a bad afternoon.

## 4. Tier caveats — state them, never skip them silently

- **`1h` cannot evaluate the backlog rule** ("climbing past ~2 hours" needs a window longer than its threshold).
  Print `not evaluable at 1h` rather than letting it pass by default.
- **`72h` / `2w` expect restarts** — deploys are routine over three days; only `OOMKilled` or a non-zero exit
  escalates. At `1h`, any restart is worth reporting.
- **A long window says nothing about the last few minutes.** If the anchor gap (`now - last_log_ts`) exceeds one
  bucket it belongs in the header *and* the verdict sentence. Conversely a short window says nothing about a slow
  leak — after a GREEN `1h`, offer a wider tier. Offer, never run.

## 5. Edge cases

- **Two env tokens** (`staging and prod`) — one env per run. Ask which, or run the first and offer the second.
- **Period beyond SigNoz retention** — report the window actually covered, not the one requested, and say which.
- **Zero log lines in the window** — say so and offer to widen. Never widen automatically: the verdict is RED by
  definition, and quietly changing the window hides that.
