# Commands reference — check-index

Exact recipes for the live reads. All read-only `GET`s against the ES **data** endpoint. One env per run.

> ## API key privileges
>
> The current API key has **full read access, including `cluster:monitor`** (verified 2026-06-04) — `_cat/*` and `_cluster/*` work. Use `_cat/indices/<pat>?bytes=b&format=json` for the quick volume/partition/shard listing; it returns `index` · `docs.count` · `store.size` · `pri` · `rep` in one call. The index-level APIs below still work and are used where `_cat` can't supply the field — **ILM phase** (`_ilm/explain`) and **tier preference** (`_settings`) — and as the fallback if the key is ever rotated to a restricted one:
>
> | Need | Endpoint |
> |---|---|
> | per-index docs + size + shards | `_cat/indices/<pat>?bytes=b&format=json` (or `<pat>/_stats/docs,store?level=indices`) |
> | ILM phase per index | `<pat>/_ilm/explain` |
> | data tier per index | `<pat>/_settings/index.routing.allocation.include._tier_preference` |
> | does the index exist / alias targets | `_resolve/index/<pat>` (or `_cat/aliases`) |
>
> **Still true regardless of the key:**
> - **Comma-separated names 404** on `_component_template/<a,b,c>` — `resource_not_found_exception` treating the whole comma string as one name (cluster quirk, *not* a privilege issue). Use one wildcard call + `jq` filter (step 2).
> - **Never capture a large JSON body into a shell variable** (`X=$(esget …)`) and then pipe it to `jq` — embedded newlines/control chars trigger `jq: parse error: Invalid string: control characters …`. Always pipe `curl`/`esget` **directly** into `jq`, or write it to a file.
>
> If a 403 ever appears, the key was rotated to a restricted one — flag it and prefer the index-level columns above; a 403 is **not** "index missing".

## 0. Resolve endpoint + API key (never print the key)

Endpoints are not secret (they're in the repo's tfvars); the **key is**. Read it from the AWS SSM SecureString **`/chat-retrieval/elastic-mcp-api-key`** in the env-matched account (via `nine aws exec`), and keep it in a shell var only. SSM is the **only** source — the `elasticsearch-*` MCP servers in `~/.claude.json` now fetch the same key from this SSM param at launch via a wrapper script (`claude-workspace/.claude/bin/elasticsearch-*-mcp.sh`), so there's no plaintext key in `~/.claude.json` to fall back to. If `nine`/SSM is unreachable (no SSO/VPN), the read can't run — refresh `nine` auth, don't proceed keyless.

**Shell state does not persist between Bash tool calls.** Re-declare `ENV`/`ES`/`IDX`, re-load `$KEY`, and re-define `esget` at the top of **every** Bash call in this skill — you cannot rely on a variable set in a previous call.

```bash
ENV=staging            # or: production  (from Step 1)
IDX=type_agnostic-primary   # the chosen index/template name (from Step 1)

if [ "$ENV" = "production" ]; then
  ES="https://ninefin-prod.es.vpce.eu-west-1.aws.elastic-cloud.com:443"
  SRV="elasticsearch-prod"
  AWS_ACCT="production"
  AWS_ROLE="ddep-team-chat-retrieval"   # prod role; power-access is invalid on prod
else
  ES="https://staging2.es.vpce.eu-west-1.aws.elastic-cloud.com:443"
  SRV="elasticsearch-staging"
  AWS_ACCT="staging"
  AWS_ROLE="power-access"
fi

# Sole source — the SSM SecureString in the env-matched account (same key the
# elasticsearch-* MCP server fetches at launch). $SRV is unused for key lookup now
# but still names the matching MCP server for cross-referencing.
# --query/--output keep the value off the terminal; strip any leading "ApiKey "/"Authorization: "
# so $KEY is the bare key the curl header expects. 2>/dev/null hides nine/aws chatter, not the value.
KEY=$(nine aws exec -a "$AWS_ACCT" --role "$AWS_ROLE" -- \
        aws ssm get-parameter --name /chat-retrieval/elastic-mcp-api-key \
        --with-decryption --query Parameter.Value --output text 2>/dev/null \
      | sed -E 's/^(Authorization: *)?ApiKey +//')
SRC="SSM /chat-retrieval/elastic-mcp-api-key ($AWS_ACCT)"

# Sanity check WITHOUT revealing the key. Empty/"None" ⇒ nine/SSM unreachable
# (SSO expired or off VPN) — refresh `nine` auth and retry; do NOT proceed keyless.
[ -n "$KEY" ] && [ "$KEY" != "None" ] && echo "key loaded (${#KEY} chars) from $SRC" || echo "NO KEY FOUND — refresh nine auth (SSO/VPN); SSM is the only source"

# Helper — use for every call. Do not echo $KEY anywhere else.
# -w prints the HTTP status on its own line so you can spot a 403/401 without dumping the key.
esget () { curl -sS -w '\nHTTP %{http_code}\n' --max-time 25 -X GET "$ES/$1" -H "Authorization: ApiKey $KEY"; }
```

`IDX` = the chosen index/template name (e.g. `type_agnostic-primary` or `public_pdfs-body_search`); `PAT="${IDX}-*"`.

## 1. Index template

```bash
esget "_index_template/$IDX"
```

Pull from the response (`.index_templates[0].index_template`):

- `index_patterns` — e.g. `["type_agnostic-primary-*"]` (gives the partition glob for steps 3–4).
- `priority`, `template.mappings.dynamic`.
- `template.aliases` — the write/read alias name (e.g. `type_agnostic-primary-alias`).
- `composed_of` — the ordered component-template list for step 2 (may be absent/empty → inline mappings).
- `template.settings.index.lifecycle.name` — the ILM policy name for step 3 (may be absent → no ILM).
- `template.settings.index.lifecycle.parse_origination_date` — `"true"` means date-based partitioning is wired in.

Empty `{"index_templates":[]}` → the name isn't a template here; jump to the `_resolve/index` fallback (below) before concluding anything.

**Empty-template fallback — `_resolve/index`.** It's purpose-built for existence + alias resolution, so use it (over `_cat`) to tell "wrong name" from "wrong env":

```bash
esget "_resolve/index/${IDX}*" | jq -c '{indices:(.indices|length), aliases:(.aliases|length),
  first:(.indices[0].name // null), alias0:(.aliases[0].name // null)}'
```

Non-zero `indices`/`aliases` ⇒ the index exists in this env (the template is just named differently or is a legacy non-templated index). Zero ⇒ likely wrong env or genuinely absent — report that, do **not** silently retry the other environment.

## 2. Component templates

Only if `composed_of` is non-empty. **Comma-separated names do _not_ work** on `_component_template/<a,b,c>` with this key/cluster — it 404s with `resource_not_found_exception` treating the whole comma string as one name. Instead fetch with a **wildcard** and filter to the `composed_of` list in `jq`, piping `curl` straight into `jq` (don't slurp into a var):

```bash
# COMPOSED is the composed_of array as a JSON array string from step 1, e.g.
# '["time_based_monthly","document_embedding__jina_v3", ...]'
esget "_component_template/*" | jq -r --argjson want "$COMPOSED" '
  (.component_templates | map({(.name): .component_template}) | add) as $m
  | $want[] as $n
  | ($m[$n]) as $c
  | "\($n)\tv\($c.version // "-")\tfields=\(($c.template.mappings.properties // {})|length)\tsettings-only=\((($c.template.mappings.properties // {})|length)==0 and (($c.template.settings // {})|length)>0)"'
```

(If you don't have `$COMPOSED` handy, hard-code the array inline with `--argjson want '[...]'`.) This preserves compose order (it iterates `$want`, not the response), and a missing name surfaces as a blank/`null` row rather than 404ing the whole call.

Summarise each as: name · `version` · count of `template.mappings.properties` (top-level field count) · whether it's settings-only (0 fields but carries settings — e.g. `time_based_monthly`, `synonyms_distress__v1`). Don't dump full mappings unless asked. If `composed_of` was absent, skip this and record "inline mappings — no component templates".

## 3. ILM lifecycle policy + phase/tier distribution

If step 1 found a lifecycle name (`LCY`), fetch the policy for its phase definitions (`min_age` + actions):

```bash
esget "_ilm/policy/$LCY"      # report min_age + action names per hot/warm/cold/delete; "no ILM policy attached" if no LCY
```

Then build the **distribution table — always, ILM or not**. Each index is bucketed by its **ILM phase** when ILM-managed, else by its **data-tier preference** (`data_content` / `data_hot` / `data_warm` / …) — an unmanaged index still physically resides on a tier, and that's the "where does this data sit" signal the report needs. The table carries indices · docs · size (GB) · **% of total volume** per bucket.

Join `_ilm/explain` (managed + phase), `_settings` (tier), and `_stats/docs,store?level=indices` (docs + bytes — `_cat/indices?bytes=b` works too, but `_stats` gives clean integer bytes for the join). Write each payload to a file (avoids the shell-var control-char trap) and combine with one `jq`:

```bash
PAT="${IDX}-*"
D=$(mktemp -d)   # fresh dir per run — avoids zsh `noclobber` blocking `>` and stale data from a prior index
esget "${PAT}/_ilm/explain" \
  | jq '[.indices | to_entries[] | {index:.key, managed:.value.managed, phase:(.value.phase // null)}]' > "$D/phases.json"
esget "${PAT}/_settings/index.routing.allocation.include._tier_preference?flat_settings=true" \
  | jq '[to_entries[] | {index:.key, tier:(.value.settings["index.routing.allocation.include._tier_preference"] // "unset")}]' > "$D/tiers.json"
esget "${PAT}/_stats/docs,store?level=indices" \
  | jq '[.indices | to_entries[] | {index:.key, docs:.value.primaries.docs.count, bytes:.value.total.store.size_in_bytes}]' > "$D/vol.json"

jq -nr --slurpfile p "$D/phases.json" --slurpfile t "$D/tiers.json" --slurpfile v "$D/vol.json" '
  ($p[0] | map({(.index): .}) | add) as $ph
  | ($t[0] | map({(.index): .tier}) | add) as $tr
  | ($v[0]) as $rows
  | ($rows | map(.bytes) | add) as $total
  | $rows
  | map(. + {bucket: (if ($ph[.index].managed // false) then ($ph[.index].phase // "unknown") else ("tier:" + ($tr[.index] // "unset")) end)})
  | group_by(.bucket)
  | map({bucket:.[0].bucket, indices:length, docs:(map(.docs)|add),
         gb:((map(.bytes)|add)/1073741824*100|round/100),
         pct:((map(.bytes)|add)/$total*1000|round/10)})
  | sort_by(-.gb)
  | .[] | "\(.bucket): \(.indices) indices, \(.docs) docs, \(.gb)GB, \(.pct)%"'
rm -rf "$D"
```

`store.size_in_bytes` is total store incl. replicas; `/1073741824` → GB; `pct` = share of total bytes. When ILM-managed the bucket is the phase (`hot`/`warm`/…); when unmanaged it's `tier:<name>` (e.g. `tier:data_content`, the content/hot-equivalent tier). If `_ilm/explain` 403s (`read_ilm` missing), fall back to the tier-only bucketing and note "ILM phase unavailable — bucketed by data tier". (Note: a type_agnostic warm-phase index can still report tier `data_content` — bucket by **phase** when managed; tier is only the fallback signal.)

## 4. Partitioning strategy + shards (from live indices)

Enumerate the partition indices, their docs, and the shard totals in **one `_cat/indices`** call:

```bash
PAT="${IDX}-*"
esget "_cat/indices/${PAT}?h=index,docs.count,store.size,pri,rep&bytes=b&format=json&s=index" | jq -r '
  (sort_by(.index)) as $ix
  | "count=\($ix|length)",
    "first=\($ix[0].index)",
    "last=\($ix[-1].index)",
    "primary_shards=\([$ix[].pri|tonumber]|add)",
    "total_shards=\([$ix[]|(.pri|tonumber)*(1+(.rep|tonumber))]|add)",
    ($ix[] | select((."docs.count"|tonumber)==0) | "proxy/base (docs=0): \(.index)")'
```

`${IDX}-*` matches only the dated children, not the bare base index `${IDX}` (the hyphen is required) — so the ingest proxy, if it's the bare base, won't show here. If step 3's distribution found a `docs=0` index, that's the proxy. (Index-level fallback if `_cat` is ever restricted: `${PAT}/_stats/docs?level=indices` for the list + `${PAT}/_settings/index.number_of_shards,index.number_of_replicas?flat_settings=true` for shards.)

Infer the strategy from the concrete index names behind the pattern:

- **monthly** — dated suffixes resolving to a month: `…-2000.03.01`, `…-1999-07`, `…-2024.05`. (type_agnostic uses `YYYY.MM.01`; public_pdfs uses `YYYY-MM` — both monthly.)
- **yearly** — one bucket per year: `…-2024`, or `…-YYYY.01.01` only.
- **none** — a single concrete index / no dated children (just the base index or alias target).

Cross-check with `parse_origination_date` from step 1 (`true` ⇒ date-based). Report the inferred strategy, the **count** of partition indices, the date span (earliest→latest suffix, ignoring the proxy), and total docs. A base/proxy index with `docs.count: 0` alongside dated children is the ingest proxy — note it, don't mistake it for "not partitioned".

## 5. Data volume by year

Aggregate the partition indices by calendar year — same pattern as step 4, just grouped differently. Reuses the `_cat/indices` call (re-fetch or write to a temp file in step 4 and reference it here):

```bash
PAT="${IDX}-*"
D=$(mktemp -d)
esget "_cat/indices/${PAT}?h=index,docs.count,store.size&bytes=b&format=json&s=index" > "$D/cat_yr.json"
jq -r '
  . as $ix
  | (map(."store.size" | tonumber) | add) as $total
  | map(. + {
      year: ((.index | match("(20\\d{2}|19\\d{2})") | .captures[0].string) // "unknown")
    })
  | group_by(.year)
  | map({
      year: .[0].year,
      partitions: length,
      docs: (map(."docs.count" | tonumber) | add),
      gb: ((map(."store.size" | tonumber) | add) / 1073741824 * 100 | round / 100),
      pct: ((map(."store.size" | tonumber) | add) / $total * 1000 | round / 10)
    })
  | sort_by(.year)
  | .[] | "\(.year)\t\(.partitions)\t\(.docs)\t\(.gb) GB\t\(.pct)%"
' "$D/cat_yr.json"
rm -rf "$D"
```

The year is extracted by matching the first 4-digit group starting with `20` or `19` in the index name — works for all known partition formats (`YYYY.MM.01`, `YYYY-MM`, `YYYY`). Each row: year · count of partitions that year · total docs · total size (GB, incl. replicas) · share of total volume. Sort ascending by year so the table reads chronologically. If `match` finds no year (e.g. the base/proxy index matched by the pattern), those rows fall into `"unknown"` — omit them from the year table and note "proxy/base excluded" in the summary.

## Notes

- **Comma-separated names are unreliable here.** `_component_template/<a,b,c>` 404s (cluster quirk — treats the comma string as one name), so prefer one wildcard call + `jq` filter (step 2). For `_ilm/policy` you usually have exactly one policy name, so no list is needed.
- `_cat/*` and `_cluster/*` work with the current key (full read incl. `cluster:monitor`) — step 4 uses `_cat/indices`. The index-level APIs (`_stats`/`_settings`/`_ilm/explain`/`_resolve/index`) remain the fallback if the key is rotated to a restricted one.
- Pretty-print any payload for inspection with `python3 -m json.tool`, but keep the chat report summarised (see `output.md`).
- Every call goes through `esget` so the key only ever lives in `$KEY`.
