---
name: check-index
description: Report the live Elasticsearch index definition for one index in one environment (staging or production) by reading the deployed index template, the component templates it composes, the attached ILM lifecycle policy, and the partitioning strategy (monthly / yearly / none) inferred from the live indices. Resolves the environment and index first (asks if not supplied), then delegates the live reads to the read-only `ingestion-inspector` subagent in the background and relays its report when it lands. Quick-picks `public_pdfs-body_search` and `type_agnostic-primary`, but any index/template name can be supplied. Triggers when the user runs `/check-index`, or asks things like "check the index definition", "what component templates does type_agnostic-primary use", "what's the ILM policy on public_pdfs-body_search", "how is this index partitioned", "is this index monthly or yearly", "show me the index template".
allowed-tools:
  - AskUserQuestion
  - Agent
  - Read
  - Bash(nine aws exec:*)
  - Bash(curl:*)
  - Bash(jq:*)
  - Bash(python3:*)
  - Bash(sed:*)
  - Bash(mktemp:*)
  - Bash(rm:*)
  - Bash(head:*)
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 3.2.0
  category: ops
  tags: [elasticsearch, index-template, component-template, ilm, partitioning]
---

# Check Index Definition

## Purpose

Answer "how is this ES index set up **right now**, in this env?" for **one** index by reading the **live deployed** definition (not the Terraform source), in five parts:

1. **Index template** — `index_patterns`, `priority`, `dynamic`, the lifecycle ref, `composed_of`.
2. **Component templates** — the `composed_of` list (or "inline mappings — none").
3. **ILM policy** — phases (`hot`/`warm`/`cold`/`delete`) with `min_age` + actions (or "none attached"), plus a phase/tier volume-distribution table.
4. **Partitioning** — `monthly` / `yearly` / `none`, inferred from the live dated indices + `parse_origination_date`.
5. **Data volume by year** — docs · size · % per calendar year across all partitions.

Read-only, env-matched. The reads hit the ES **data** endpoint with `curl` (the Agent Builder MCP can't read templates/ILM; the Kibana proxy 404s) and are **delegated to the read-only `ingestion-inspector` subagent in the background**. This skill just resolves env + index, spawns the agent, ends its turn, and relays the report. Source of truth = the running cluster.

Quick-pick indices (**Other** accepts any name) — don't assume one shape; report what comes back:

- **`type_agnostic-primary`** — `composed_of` ~15 component templates, ILM `type_agnostic-primary-lifecycle`, monthly `…-YYYY.MM.01`, `dynamic: strict`.
- **`public_pdfs-body_search`** — large **inline** mappings (incl. `body_embedding` dense_vector) + a couple component templates; monthly `…-YYYY-MM`; **no ILM** (unmanaged, on `data_content`).

## Critical rules

1. **Delegate to `ingestion-inspector`, in the background.** Resolve env + index, spawn with `run_in_background: true`, ack in one line, **end the turn**. Relay the report when the harness says the agent finished. Don't run the reads inline except via the fallback below.
2. **Ask env first, then index** — one env + one index per run, never both envs. No default; if `$ARGUMENTS` omits either, `AskUserQuestion` once (both questions in one call).
3. **Read-only.** Relay only; never propose mutating a template, policy, or index. The agent owns endpoint/key/auth — see `ingestion-inspector` and `references/commands.md`.

## Instructions

### Step 1 — Resolve env + index

Parse `$ARGUMENTS` (lowercased): `staging` → staging; `prod`/`production` → production; any other token → index. `AskUserQuestion` once for whatever's missing — **Environment** (`staging`/`production`) and **Index** (`public_pdfs-body_search`, `type_agnostic-primary`; auto-added **Other** = any name).

### Step 2 — Spawn the background subagent

Call `Agent` with `subagent_type: ingestion-inspector`, `run_in_background: true`, `description: Check index {index} @ {env}`, and this prompt (the agent resolves endpoint/key from the env itself — don't pass them):

```
check-index mode. env={staging|production}  index={index_or_template_name}

Read the live deployed definition of this ONE index in this ONE env and return the report.
Follow exactly:
  - .claude/skills/check-index/references/commands.md   (the four GET reads + jq + partition heuristic)
  - .claude/skills/check-index/references/output.md      (the report shape — four tables)

Reads in order: (1) index template; (2) component templates (composed_of, or "inline — none");
(3) ILM policy + phase/tier volume distribution (or "no ILM — bucket by tier"); (4) partitioning
(monthly/yearly/none) from the live indices + parse_origination_date; (5) data volume by year
(docs + size + % per calendar year, sorted ascending, proxy/base excluded).

Return ONLY the formatted report (header + five tables + one summary sentence). If _index_template
is empty, use _resolve/index/<idx>* on the SAME endpoint to tell "wrong name" from "wrong env" — do
NOT retry the other environment.
```

After spawning, send one line: `Kicked off background index check ({index} @ {env}) — I'll relay the report when it lands.` Then **end the turn** — don't poll or block.

**Fallback — agent not loaded.** If the `Agent` call errors because `ingestion-inspector` isn't available (just added, session not restarted), run inline instead: follow `references/commands.md` exactly (the `Bash(curl:*)`/`jq`/etc. tools stay allowed for this), render per `references/output.md`, and note you ran inline.

### Step 3 — Relay the report

On completion, relay the agent's message **verbatim** — header + four tables + summary sentence; don't reformat or summarize. Offer raw JSON of a section, or a cross-env / cross-index comparison, as follow-ups (each is just another background `ingestion-inspector` spawn). If the agent returns an error, relay it verbatim, apply Troubleshooting, and don't retry from the main thread.

## Troubleshooting

`ingestion-inspector` surfaces failures as one-liners — relay them and apply the fix. **A failure is never "the index doesn't exist."**

- **`need env … and an index`** → Step 1 miss; resolve both (AskUserQuestion) and re-spawn.
- **curl connection/timeout** → VPN (`*.es.vpce…` is VPC-only); confirm VPN, retry.
- **HTTP 401** → stale/rotated key; re-read SSM `/chat-retrieval/elastic-mcp-api-key`.
- **`nine aws exec` fails** → SSO/VPN; refresh `nine` auth — don't proceed keyless.
- **HTTP 403** → key restricted; the agent falls back to the index-level APIs in `commands.md`.
- **Empty `_index_template`** → agent uses `_resolve/index/<idx>*` (same env) to tell wrong-name from wrong-env.
