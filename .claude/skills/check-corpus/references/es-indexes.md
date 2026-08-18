# ES indexes — fetch reference

What the live reads pull and where they bite. **Fetching only** — presentation lives in
[visualisation.md](visualisation.md). Feeds `es-template`, `es-layout` (reads 2–3 land in one
section), and `es-volume-by-year`. `scripts/scan-es-indexes.sh` owns endpoint selection, the SSM key
load, and every `jq` shape below — run it rather than reassembling the calls. **Component templates
are never fetched**: a large payload no section renders, so read 1 returns `composed_of_count` only.

**Progress** — `_cat/indices` runs **first** (one call, and it yields the index list), then
`_ilm/explain` and the tier `_settings` read run in **batches of 12 index names**, emitting
`progress\tindexes 24/68` to stderr after each; `--progress-file <path>` appends the same as
`HH:MM:SS\tes\t<message>`. Batching costs ~2×⌈N/12⌉ calls instead of 2 wildcard ones, so a long run is
observable and each response stays small. Always pass a progress file — it's the only way the main
session sees a backgrounded run advance.

## Endpoint, role, key

| env | ES data endpoint | AWS role |
|---|---|---|
| staging | `https://staging2.es.vpce.eu-west-1.aws.elastic-cloud.com:443` | `power-access` |
| production | `https://ninefin-prod.es.vpce.eu-west-1.aws.elastic-cloud.com:443` | `ddep-team-chat-retrieval` |

VPCE hosts, VPN-only — note `.es.` (data), not the `.kb.` Kibana host the MCP config stores. The key's
**only** source is the SSM SecureString `/chat-retrieval/elastic-mcp-api-key` in the env-matched
account via `nine aws exec`: no plaintext fallback, keep it in `$KEY`, send as
`Authorization: ApiKey $KEY`, never echo it. `IDX` = the chosen name, `PAT="${IDX}-*"`.

## The four reads

| # | Section | Script block | Endpoint | Pull |
|---|---|---|---|---|
| 1 | `es-template` | `1. Template` | `_index_template/$IDX` | `index_patterns`, `priority`, `mappings.dynamic`, inline field count, `composed_of_count`, `aliases`, `lifecycle.name` (→ `LCY`), `parse_origination_date` |
| 2 | `es-layout` (lifecycle) | `2a` + `2b` | `_ilm/policy/$LCY`, then `_ilm/explain` + `_settings/…_tier_preference` **per 12-index batch** | Per phase: `min_age` + action names; per bucket: indices, docs, bytes |
| 3 | `es-layout` (partitioning) | `3. Partition summary` | `_cat/indices/$PAT?h=index,docs.count,store.size,pri,rep&bytes=b&format=json&s=index` | count, first/last suffix, summed `pri`, summed `pri×(1+rep)`, any `docs.count==0` index |
| 4 | `es-volume-by-year` | `4. Volume by year` | same `_cat/indices` payload | Group by year, summing docs and bytes |

- **1** — zero `composed_of` ⇒ inline mappings, and the inline field count is then the real mapping
  size. The names are deliberately not carried through.
- **2** — bucket by **ILM phase** when managed, else `tier:<data-tier>` — an unmanaged index still
  sits on a tier, and a warm-phase index can report `data_content`, so phase always wins when managed.
  On an `_ilm/explain` 403 (missing `read_ilm`) go tier-only and say so. `%` is the bucket's share of
  total bytes; `store.size_in_bytes` includes replicas, so `/1073741824` → GB.
- **3** — infer from live names: **monthly** (`…-YYYY.MM.01`, `…-YYYY-MM`), **yearly** (`…-YYYY`), or
  **none**, cross-checked against `parse_origination_date`. `${IDX}-*` needs the hyphen so it matches
  only dated children — a bare base index at `docs.count: 0` beside them is the ingest proxy, not
  evidence of "not partitioned".
- **4** — year is the first `19xx`/`20xx` group in the name; group rows by it and return per year
  ascending `partitions`, `docs`, `bytes`, `pct` (share of the in-window byte total), `cumulative_pct`.
  **Zero-fill the span** with explicit 0% rows — an omitted row reads as a bug, a zero as the finding
  it is. **Exclude `unknown`-year rows** (the undated proxy), returned separately as `excluded`. **Add
  `total_bytes_all_time`** unless the period is `all`, so a windowed 100% isn't read as the corpus.
- **Period** — no flag; the script returns every partition and the *agent* filters, keeping one when
  its suffix month overlaps the window from [scoping.md §4](scoping.md#4-period--es-bounds). Reads 2–4
  only — read 1 and the ILM phase definitions are structural. Monthly is the granularity floor, so a
  sub-month window still resolves to one partition: say so, and report in-window *and* total counts.

## Traps and failure modes

Each exits non-zero with a one-line message: relay it verbatim, and render the failing section with its
error rather than dropping it.

- **exit 2** `invalid --env` / `missing --idx` — scoping miss, re-ask; **exit 3** `NO KEY` — SSO/VPN
  expired, run `nine login` and re-run.
- **`curl` timeout or TLS error** — the `*.es.vpce…` host is VPC-only; confirm the VPN, then retry.
- **HTTP 401** — key stale or rotated in SSM; re-read the parameter and confirm a fresh id.
- **HTTP 403 is not "index missing"** — the key was rotated to a restricted one (`_cat/*` needs
  `cluster:monitor`; `_stats`/`_settings`/`_ilm/explain`/`_resolve/index` are index-level). Flag it
  rather than silently substituting recipes.
- **`{"index_templates":[]}`** — don't conclude "missing". Run `_resolve/index/${IDX}*`: non-zero
  `indices`/`aliases` ⇒ exists but isn't a template; zero ⇒ wrong env or absent. **Never retry the
  other env silently.**
- **Manual-run hygiene** — never slurp a large JSON body into a shell var before `jq` (control chars
  give `jq: parse error`); pipe `curl` into `jq` or a file under a fresh `mktemp -d`. Shell state
  doesn't persist between calls: re-declare `ENV`/`ES`/`IDX`, reload `$KEY`, redefine `esget` each time.
