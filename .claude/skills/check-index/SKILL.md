---
name: check-index
description: Report the live Elasticsearch index definition for one index in one environment (staging or production) by reading the deployed index template, the component templates it composes, the attached ILM lifecycle policy, and the partitioning strategy (monthly / yearly / none) inferred from the live indices. Reads directly from the ES data endpoint via curl using the API key already in the MCP config; read-only, no writes. Asks for the environment and the index first; quick-picks `public_pdfs-body_search` and `type_agnostic-primary`, but any index/template name can be supplied. Triggers when the user runs `/check-index`, or asks things like "check the index definition", "what component templates does type_agnostic-primary use", "what's the ILM policy on public_pdfs-body_search", "how is this index partitioned", "is this index monthly or yearly", "show me the index template".
allowed-tools:
  - AskUserQuestion
  - Read
  - Bash(curl:*)
  - Bash(jq:*)
  - Bash(python3:*)
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 2.0.0
  category: ops
  tags: [elasticsearch, index-template, component-template, ilm, partitioning]
---

# Check Index Definition

## Purpose

Answer "how is this index actually set up **right now**, in this environment?" for **one** Elasticsearch index by reading the **live deployed** definition — not the Terraform source. Four things, in order:

1. **Index template** — name (matches the index/option), `index_patterns`, `priority`, `dynamic`, the lifecycle reference.
2. **Component templates** — the `composed_of` list the template stacks (or "none / inline mappings" for self-contained templates).
3. **ILM lifecycle policy** — the attached policy's phases (`hot`/`warm`/`cold`/`delete`), each `min_age` and actions (or "none attached").
4. **Partitioning strategy** — `monthly` / `yearly` / `none`, inferred from the live time-based indices behind the alias plus the template's `parse_origination_date`.

Read-only. Hits the ES **data** endpoint directly with `curl` (the Agent Builder MCP tools can't read templates/ILM, and the Kibana console proxy 404s). Source of truth = the running cluster, per the user's choice of env.

The two indices this skill is built around (quick picks; **Other** accepts any name):

- **`type_agnostic-primary`** — newer scheme: `composed_of` ~15 component templates, ILM `type_agnostic-primary-lifecycle`, monthly partition (`…-YYYY.MM.01`), `dynamic: strict`.
- **`public_pdfs-body_search`** — older scheme: large **inline** mappings on the template (incl. `body_embedding` dense_vector) **plus** a couple of component templates (`company_metadata`, `synonyms_distress__v1`) — not purely self-contained. Monthly partition with a different naming format (`…-YYYY-MM`, hyphenated, no day suffix). **No ILM** — indices are unmanaged and sit on the `data_content` tier. Handle the shape that comes back; don't assume the type_agnostic shape.

## Critical rules

1. **Ask env first, then index.** One env + one index per invocation — never both envs. No sensible default for either; if `$ARGUMENTS` doesn't supply them, `AskUserQuestion` once (both questions in one call).
2. **Live read, env-matched endpoint + key.** staging → `https://staging2.es.vpce.eu-west-1.aws.elastic-cloud.com:443`; production → `https://ninefin-prod.es.vpce.eu-west-1.aws.elastic-cloud.com:443`. The API key comes from the matching `~/.claude.json` MCP entry (`elasticsearch-staging` / `elasticsearch-prod`). Never cross envs.
3. **Never print the API key.** Load it into a shell variable and pass it only in the `Authorization` header. Never echo it, never paste it into chat, never write it to a file. See `references/commands.md`.
4. **Read-only.** Only `GET` requests. Never `PUT`/`POST`/`DELETE` against the cluster. Never propose mutating a template, policy, or index.
5. **Both endpoints are VPCE** — only resolve on the 9fin VPN. A connection failure is almost always VPN, not a missing index or bad key. Say so; don't conclude the index doesn't exist.
6. **Don't assume a shape.** If `composed_of` is absent, report "inline mappings, no component templates". If no `index.lifecycle.name` is set, report "no ILM policy attached". Derive partitioning from the live indices regardless.

## Instructions

### Step 1: Resolve env + index

Parse `$ARGUMENTS` (lowercased): `staging` → staging; `prod`/`production` → production; an index token (`public_pdfs-body_search`, `type_agnostic-primary`, or any other) → index. `AskUserQuestion` once for whatever's missing:

- **"Environment"** — `staging`, `production`.
- **"Index"** — `public_pdfs-body_search`, `type_agnostic-primary` (auto-added **Other** accepts any index/template name).

### Step 2: Run the four reads

Read `references/commands.md` and follow it exactly — it covers endpoint+key resolution from `~/.claude.json`, the four `GET` calls (`_index_template`, `_component_template`, `_ilm/policy`, `_cat/indices`), and the partition-inference heuristic. If `_index_template/<idx>` returns no templates, fall back to `_cat/indices/<idx>*` to distinguish "wrong name" from "wrong env" — do **not** silently retry the other environment.

### Step 3: Render the report

Follow `references/output.md`. Lead with `{index} @ {env}`, then the four sections (template / component templates / ILM / partitioning), each tight. Offer the full raw JSON of any section and a cross-env or cross-index comparison as follow-ups.

## Troubleshooting

- **`curl` connection/timeout:** VPN — the `*.es.vpce…` endpoints are VPC-only. Confirm the user is connected, then retry. Not a missing index.
- **HTTP 401:** the API key in `~/.claude.json` is stale/rotated — the MCP server would be failing too. Flag it; don't treat as "index not found".
- **HTTP 403 on a specific path:** the key lacks that privilege (e.g. `read_ilm`). The current keys read all four paths fine; if this appears, report which path 403'd rather than failing silently.
- **Empty `_index_template` result:** use `_cat/indices/<idx>*` on the **same** endpoint to tell "wrong name" from "wrong env" — the same name doesn't necessarily exist in both staging and prod.
- **Many component templates:** fetch them in one comma-separated `_component_template` call; summarise each as name + version + field count. Only expand a component's full mappings on request.
