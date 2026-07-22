---
name: check-index
description: Report the live Elasticsearch index definition for one index in one environment (staging or production) by reading the deployed index template, the component templates it composes, the attached ILM lifecycle policy, and the partitioning strategy (monthly / yearly / none) inferred from the live indices. Resolves the environment and index first (asks if not supplied), then delegates the live reads to the read-only `ingestion-inspector` subagent in the background — the agent invokes the bundled `scripts/check-index.sh` wrapper and formats the result. Quick-picks `public_pdfs-body_search` and `type_agnostic-primary`, but any index/template name can be supplied. Triggers when the user runs `/check-index`, or asks things like "check the index definition", "what component templates does type_agnostic-primary use", "what's the ILM policy on public_pdfs-body_search", "how is this index partitioned", "is this index monthly or yearly", "show me the index template".
allowed-tools:
  - Agent
  - AskUserQuestion
  - Bash(bash .claude/skills/check-index/scripts/check-index.sh:*)
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 6.0.0
  category: ops
  tags: [observability, elasticsearch, index-template, ilm]
---

# Check Index Definition

## Purpose

Answer "how is this ES index set up **right now**, in this env?" for **one** index by reading the **live deployed** definition (not the Terraform source), in five parts:

1. **Index template** — `index_patterns`, `priority`, `dynamic`, the lifecycle ref, `composed_of`.
2. **Component templates** — the `composed_of` list (or "inline mappings — none").
3. **ILM policy** — phases (`hot`/`warm`/`cold`/`delete`) with `min_age` + actions (or "none attached"), plus a phase/tier volume-distribution table.
4. **Partitioning** — `monthly` / `yearly` / `none`, inferred from the live dated indices + `parse_origination_date`.
5. **Data volume by year** — docs · size · % per calendar year across all partitions.

Read-only, env-matched. The live reads are done by the bundled wrapper script `scripts/check-index.sh` (SSM key load + ES data-endpoint GETs). The script owns all shell interpolation internally so the hardcoded shell-safety checks don't fire in the outer Bash call. Execution is delegated to the read-only `ingestion-inspector` subagent (background) so the main session doesn't block — the agent runs the script once and returns the formatted report.

Quick-pick indices (**Other** accepts any name) — don't assume one shape; report what the script returns:

- **`type_agnostic-primary`** — `composed_of` ~15 component templates, ILM `type_agnostic-primary-lifecycle`, monthly `…-YYYY.MM.01`, `dynamic: strict`.
- **`public_pdfs-body_search`** — large **inline** mappings (incl. `body_embedding` dense_vector) + a couple component templates; monthly `…-YYYY-MM`; **no ILM** (unmanaged, on `data_content`).

## Critical rules

1. **Delegate to `ingestion-inspector`, in the background.** Resolve env + index, spawn the agent with `run_in_background: true`, send a one-line ack, **end the turn**. The agent invokes `scripts/check-index.sh` with literal args and returns the report. Relay it verbatim when the harness signals completion.
2. **Ask env + index first — one env, one index per run, never both envs.** No default; if `$ARGUMENTS` omits either, call `AskUserQuestion` once with both questions in one call.
3. **Read-only.** The script only runs `GET` requests. Relay the report; never propose mutating a template, policy, or index.
4. **A failure is never "the index doesn't exist" without evidence.** The script's Section 1 emits `EMPTY` followed by a `1b. Resolve` block. Non-zero `indices`/`aliases` there ⇒ the index exists but isn't a template; zero ⇒ wrong env or genuinely absent. Do **not** silently retry the other environment.

## Instructions

### Step 1 — Resolve env + index

Parse `$ARGUMENTS` (lowercased): `staging` → staging; `prod`/`production` → production; any other token → index. `AskUserQuestion` once for whatever's missing — **Environment** (`staging`/`production`) and **Index** (`public_pdfs-body_search`, `type_agnostic-primary`; auto-added **Other** = any name).

### Step 2 — Spawn the background subagent

Call the `Agent` tool with:

- `subagent_type: ingestion-inspector`
- `run_in_background: true`
- `description`: `Check index {idx} @ {env}`
- `prompt`: `Run check-index mode for env={env}, index={idx}. Invoke bash .claude/skills/check-index/scripts/check-index.sh --env {env} --idx {idx} with literal args, then format its output per check-index/references/output.md.`

The `ingestion-inspector` agent's system prompt already covers the script's output sections and the report shape — you don't need to repeat them.

After spawning, send one short message: `Kicked off background index check ({idx} @ {env}) — I'll relay the report when it lands.` Then **end the turn** — don't poll or block.

**Fallback — agent not loaded.** If the `Agent` call errors because `ingestion-inspector` isn't available (just added, session not restarted, or the agent rejects the mode), run the script inline instead:

```
bash .claude/skills/check-index/scripts/check-index.sh --env {env} --idx {idx}
```

Then render per `references/output.md`. Note in the report that you ran inline.

### Step 3 — Relay the report

On completion, relay the agent's message **verbatim** — header + tables + summary sentence; don't reformat or summarize. Offer follow-ups (each is another background spawn):

- Raw JSON of a specific section (re-run a recipe fragment from `references/commands.md`).
- Same index in the other env for a drift check.
- The other quick-pick index for a comparison.

If the agent returns an error, relay it verbatim, apply Troubleshooting, and don't retry from the main thread.

## Troubleshooting

The script exits non-zero with a one-line message on the failure paths — the agent surfaces them; relay them and apply the fix.

- **`invalid --env` / `missing --idx` (exit 2)** — Step 1 miss; re-ask.
- **`NO KEY — refresh nine auth` (exit 3)** — SSO/VPN expired; run `nine login`, then re-run. Do not proceed keyless.
- **`curl` connection/timeout, TLS error** — VPN (`*.es.vpce…` is VPC-only); confirm VPN, retry.
- **HTTP 401 in the script output** — key stale/rotated in SSM; re-read `/chat-retrieval/elastic-mcp-api-key` and confirm it starts with a fresh id.
- **HTTP 403 in the script output** — key restricted; the wildcard `_component_template/*` and `_ilm/policy/*` calls need `read_ilm` / `manage_index_templates`. Flag it; don't try to substitute recipes silently.
- **`EMPTY` in Section 1 with zero indices/aliases in Section 1b** — index does not exist in this env or the name is wrong. Do NOT retry the other env silently.

For the raw recipes the script implements (endpoints, jq shape, partition heuristic), see `references/commands.md`. For the report shape (tables + summary sentence), see `references/output.md`.
