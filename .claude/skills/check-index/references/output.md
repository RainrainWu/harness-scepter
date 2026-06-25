# Report shape — check-index

One index, one env. Lead with the header, then the four sections in order (template / component templates / lifecycle / partitioning), **each rendered as a Markdown table** — no prose bullet lists for these. Keep it tight; offer raw JSON and comparisons as follow-ups rather than dumping everything.

```text
### {index} @ {env}

**Index template** `{template_name}`

| Property | Value |
|---|---|
| patterns | {index_patterns} |
| priority | {priority} |
| dynamic | {strict\|true\|false} |
| inline fields | {count} ({"all mappings from components" if 0}) |
| lifecycle | {policy_name or "none"} |
| parse_origination_date | {true\|false} |
| alias | {alias_name or "—"} |

**Component templates** ({N}, in compose order)   # or: "inline mappings — no component templates"

| # | Component template | Ver | Fields | Settings-only |
|---|---|---|---|---|
| 1 | {name} | v{version} | {field_count} | {yes if 0 fields & has settings, else —} |
| … | … | … | … | … |

**Lifecycle** `{policy_name}`   # or: "no ILM policy attached — bucketed by data tier"

| Phase / Tier | min_age | Actions | Indices | Docs | Size | % Vol |
|---|---|---|---|---|---|---|
| hot | {x} | {actions} | {n} | {docs} | {gb} GB | {pct}% |
| warm | {x} | {actions} | {n} | {docs} | {gb} GB | {pct}% |
| … | … | … | … | … | … | … |   # only phases that exist (cold/delete)

**Partitioning**

| Property | Value |
|---|---|
| strategy | {monthly \| yearly \| none} |
| naming | `{e.g. type_agnostic-primary-YYYY.MM.01}` |
| partitions | {count} ({dated} dated + {proxy?}) |
| span | {earliest_suffix} → {latest_suffix} |
| total docs | {total_docs} |
| shards | {primary_shards} primary / {total_shards} total (incl. replicas) |
| proxy/base | {name (docs=0) or "—"} |

**Data volume by year**

| Year | Partitions | Docs | Size | % Vol |
|---|---|---|---|---|
| 2020 | {n} | {docs} | {gb} GB | {pct}% |
| 2021 | {n} | {docs} | {gb} GB | {pct}% |
| … | … | … | … | … |
```

Every section is a table — render it as a table **even when there's only one row** (e.g. partitioning `none`, or a single ILM phase). Don't collapse a one-row section back into prose.

**The table always renders — even with no ILM.** Rows come from the bucketing in `commands.md` step 3: ILM **phase** (`hot`/`warm`/…) when the index is ILM-managed, else its **data tier** (`tier:data_content`, etc.). Size is total store in GB (incl. replicas); **% Vol** is that bucket's share of total bytes. For an **unmanaged** index, leave `min_age`/`Actions` as `—` and label the row by tier (e.g. `data_content (unmanaged)`) — the user still needs to see which tier the data sits on and how the volume splits, so never drop the table.

## Rules

- **Match what came back, not the expected shape.** `public_pdfs-body_search` has inline mappings and may have no ILM — say so plainly instead of forcing the type_agnostic layout.
- **Partitioning is inferred from live indices** (see `commands.md` step 4), cross-checked against `parse_origination_date`. State the evidence (count + span), not just the label.
- **Never include the API key** or full `Authorization` header in the report.
- Close with **one** summary sentence, e.g. *"`type_agnostic-primary` @ staging — monthly-partitioned, 15 component templates, hot→warm ILM at 31d."*

## Follow-ups to offer (don't do unprompted)

- Full raw JSON of any one section (`_index_template`, a specific `_component_template`, or the `_ilm/policy`).
- Same index in the **other** env (drift check) — re-run Step 2 against the other endpoint and diff.
- The **other** index for comparison.
- Expand a single component template's full field mappings.
