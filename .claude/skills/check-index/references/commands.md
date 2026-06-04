# Commands reference — check-index

Exact recipes for the live reads. All read-only `GET`s against the ES **data** endpoint. One env per run.

## 0. Resolve endpoint + API key (never print the key)

Endpoints are not secret (they're in the repo's tfvars); the **key is** — pull it from the matching MCP entry in `~/.claude.json` and keep it in a shell var only.

```bash
ENV=staging            # or: production  (from Step 1)

if [ "$ENV" = "production" ]; then
  ES="https://ninefin-prod.es.vpce.eu-west-1.aws.elastic-cloud.com:443"
  SRV="elasticsearch-prod"
else
  ES="https://staging2.es.vpce.eu-west-1.aws.elastic-cloud.com:443"
  SRV="elasticsearch-staging"
fi

# Extract "Authorization:ApiKey <key>" from the server's mcp-remote args; keep only the key.
KEY=$(jq -r --arg s "$SRV" '.mcpServers[$s].args[] | select(startswith("Authorization:ApiKey "))' ~/.claude.json | sed 's/^Authorization:ApiKey //')

# Sanity check WITHOUT revealing the key:
[ -n "$KEY" ] && echo "key loaded (${#KEY} chars)" || echo "NO KEY FOUND for $SRV"

# Helper — use for every call. Do not echo $KEY anywhere else.
esget () { curl -sS -w '\nHTTP %{http_code}\n' --max-time 25 -X GET "$ES/$1" -H "Authorization: ApiKey $KEY"; }
```

`IDX` = the chosen index/template name (e.g. `type_agnostic-primary` or `public_pdfs-body_search`).

## 1. Index template

```bash
esget "_index_template/$IDX"
```

Pull from the response (`.index_templates[0].index_template`):

- `index_patterns` — e.g. `["type_agnostic-primary-*"]` (gives the partition glob for step 4).
- `priority`, `template.mappings.dynamic`.
- `composed_of` — the component-template list for step 2 (may be absent/empty → inline mappings).
- `template.settings.index.lifecycle.name` — the ILM policy name for step 3 (may be absent → no ILM).
- `template.settings.index.lifecycle.parse_origination_date` — `"true"` means date-based partitioning is wired in.

Empty `{"index_templates":[]}` → the name isn't a template here; jump to step 4's `_cat` fallback before concluding anything.

## 2. Component templates

Only if `composed_of` is non-empty. Fetch them in **one** comma-separated call:

```bash
CT=$(echo "$COMPOSED_OF_CSV")   # e.g. document_embedding__jina_v3,document_metadata__common__v1,...
esget "_component_template/$CT"
```

Summarise each as: name · `version` · count of `template.mappings.properties` (top-level field count). Don't dump full mappings unless asked. If `composed_of` was absent, skip this and record "inline mappings — no component templates".

## 3. ILM lifecycle policy + phase/tier distribution

If step 1 found a lifecycle name (`LCY`), fetch the policy for its phase definitions (`min_age` + actions):

```bash
esget "_ilm/policy/$LCY"      # report min_age + action names per hot/warm/cold/delete; "no ILM policy attached" if no LCY
```

Then build the **distribution table — always, ILM or not**. Each index is bucketed by its **ILM phase** when ILM-managed, else by its **data-tier preference** (`data_content` / `data_hot` / `data_warm` / …) — an unmanaged index still physically resides on a tier, and that's the "where does this data sit" signal the report needs. The table carries indices · docs · size (GB) · **% of total volume** per bucket. Join `_ilm/explain` (managed + phase), `_settings` (tier), and `_cat/indices` (docs + bytes):

```bash
PAT="${IDX}-*"
D=$(mktemp -d)   # fresh dir per run — avoids zsh `noclobber` blocking `>` and stale data from a prior index
esget "${PAT}/_ilm/explain" \
  | jq '[.indices | to_entries[] | {index:.key, managed:.value.managed, phase:(.value.phase // null)}]' > "$D/phases.json"
esget "${PAT}/_settings/index.routing.allocation.include._tier_preference?flat_settings=true" \
  | jq '[to_entries[] | {index:.key, tier:(.value.settings["index.routing.allocation.include._tier_preference"] // "unset")}]' > "$D/tiers.json"
esget "_cat/indices/${PAT}?h=index,docs.count,store.size&bytes=b&format=json" > "$D/cat.json"

jq -nr --slurpfile p "$D/phases.json" --slurpfile t "$D/tiers.json" --slurpfile c "$D/cat.json" '
  ($p[0] | map({(.index): .}) | add) as $ph
  | ($t[0] | map({(.index): .tier}) | add) as $tr
  | ($c[0] | map({index, docs:(.["docs.count"]|tonumber), bytes:(.["store.size"]|tonumber)})) as $rows
  | ($rows | map(.bytes) | add) as $total
  | $rows
  | map(. + {bucket: (if ($ph[.index].managed // false) then $ph[.index].phase else ("tier:" + ($tr[.index] // "unset")) end)})
  | group_by(.bucket)
  | map({bucket:.[0].bucket, indices:length, docs:(map(.docs)|add),
         gb:((map(.bytes)|add)/1073741824*100|round/100),
         pct:((map(.bytes)|add)/$total*1000|round/10)})
  | sort_by(-.gb)
  | .[] | "\(.bucket): \(.indices) indices, \(.docs) docs, \(.gb)GB, \(.pct)%"'
rm -rf "$D"
```

`bytes=b` = raw bytes (total store, incl. replicas); `/1073741824` → GB; `pct` = share of total bytes. When ILM-managed the bucket is the phase (`hot`/`warm`/…); when unmanaged it's `tier:<name>` (e.g. `tier:data_content`, which is the content/hot-equivalent tier). If `_ilm/explain` 403s (`read_ilm` missing), fall back to the tier-only bucketing and note "ILM phase unavailable — bucketed by data tier".

## 4. Partitioning strategy (from live indices)

```bash
PAT="${IDX}-*"                      # or index_patterns[0] from step 1
esget "_cat/indices/$PAT?h=index,docs.count,pri,rep,creation.date.string&s=index&format=json"
```

Also compute **total shards** from the same payload (feeds the combined report section) — primary shards and primary+replica total:

```bash
esget "_cat/indices/$PAT?h=pri,rep&format=json" | jq -r '
  "primary_shards=\(map(.pri|tonumber) | add)",
  "total_shards=\(map((.pri|tonumber)*(1+(.rep|tonumber))) | add)",
  "indices=\(length)"'
```

Infer from the concrete index names behind the pattern:

- **monthly** — dated suffixes resolving to a month: `…-2000.03.01`, `…-1999-07`, `…-2024.05`. (type_agnostic uses `YYYY.MM.01`; public_pdfs uses `YYYY-MM` — both monthly.)
- **yearly** — one bucket per year: `…-2024`, or `…-YYYY.01.01` only.
- **none** — a single concrete index / no dated children (just the base index or alias target).

Cross-check with `parse_origination_date` from step 1 (`true` ⇒ date-based). Report the inferred strategy, the **count** of partition indices, the date span (earliest→latest suffix), and total `docs.count`. A base index with `docs.count: 0` alongside dated children is the ingest proxy — note it, don't mistake it for "not partitioned".

## Notes

- Comma-separated names work for `_index_template`, `_component_template`, and `_ilm/policy`.
- Pretty-print any payload for inspection with `python3 -m json.tool`, but keep the chat report summarised (see `output.md`).
- Every call goes through `esget` so the key only ever lives in `$KEY`.
