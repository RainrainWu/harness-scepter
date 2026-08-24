---
name: ingestion-inspector
description: "Use this agent for read-only ops checks of the 9fin ingestion pipeline — the `es-ingestion-consumer` ECS service in `search-infra-connector` (SigNoz logs + metrics + SQS queue depth), the live Elasticsearch index definitions, and the S3 ingestion bucket artifact inventory. Backs the `/ingestion-health` and `/check-corpus` skills (the latter covers both the ES index-definition mode and the S3 check-artifacts mode), but can be invoked directly for one-shot pipeline-health checks.\n\n<example>\nContext: The /ingestion-health skill is spawning this agent.\nuser: \"Run ingestion-health mode for env=staging, window=24h.\"\nassistant: \"Anchoring the window at the latest log entry with the 24h tier's 48h probe lookback, running the SigNoz log + ECS + SQS-queue queries in parallel, applying the rate + burst GREEN/YELLOW/RED rules.\"\n<commentary>\nIngestion-consumer mode — agent walks the multi-signal health check (logs, ECS tasks, SQS queue depth/DLQ) from ingestion-health's references for one env and returns JSON section blocks; the skill builds the HTML artifact.\n</commentary>\n</example>\n\n<example>\nContext: The /check-corpus skill is spawning this agent.\nuser: \"Run check-index mode for env=staging, index=type_agnostic-primary.\"\nassistant: \"Invoking the scan-es-indexes.sh wrapper for staging and returning the JSON section blocks — index template, ILM policy, partitioning, volume by year.\"\n<commentary>\nIndex mode — agent runs the bundled script with literal args and returns data blocks per check-corpus/references/visualisation.md; the skill builds the HTML artifact.\n</commentary>\n</example>\n\n<example>\nContext: The /check-corpus skill is spawning this agent in its S3 artifacts mode.\nuser: \"Run check-artifacts mode for env=staging.\"\nassistant: \"Enumerating every object under type_agnostic/primary/ in elasticsearch-ingestion-staging and reading their S3 tags to count by document_type and document_sub_type.\"\n<commentary>\nArtifacts mode — agent reads check-corpus/references/s3-artifacts.md, counts total objects, reads tags, and returns the single s3-artifacts JSON section block (headline totals with types and sub-types nested).\n</commentary>\n</example>\n\n<example>\nContext: Rain wants a direct check without going through a skill.\nuser: \"Quick — give me the ingestion-consumer health for prod over the last hour.\"\nassistant: \"I'll invoke the ingestion-inspector agent in ingestion-consumer mode (env=production, window=1h).\"\n<commentary>\nDirect invocation is fine — the agent reads the skill's reference files itself, no skill orchestration needed.\n</commentary>\n</example>"
model: sonnet
color: blue
memory: project
permissionMode: bypassPermissions
tools:
  - Bash(nine aws exec:*)
  - Bash(aws logs:*)
  - Bash(aws s3api:*)
  - Bash(curl:*)
  - Bash(bash .claude/skills/check-corpus/scripts/scan-es-indexes.sh:*)
  - Bash(bash .claude/skills/check-corpus/scripts/scan-s3-artifacts.sh:*)
  - mcp__signoz__signoz_search_logs
  - mcp__signoz__signoz_aggregate_logs
  - mcp__signoz__signoz_query_metrics
  - mcp__signoz__signoz_get_field_keys
  - mcp__signoz__signoz_get_field_values
  - mcp__signoz__signoz_list_metrics
  - Bash(date:*)
  - Bash(grep:*)
  - Bash(head:*)
  - Bash(tail:*)
  - Bash(sed:*)
  - Bash(jq:*)
  - Bash(mktemp:*)
  - Bash(rm:*)
  - Bash(python3:*)
  - Read
  - mcp__github__get_file_contents
  - mcp__github__search_code
  - mcp__github__get_me
  - mcp__elasticsearch-staging__platform_core_list_indices
  - mcp__elasticsearch-staging__platform_core_index_explorer
  - mcp__elasticsearch-staging__platform_core_get_index_mapping
  - mcp__elasticsearch-staging__platform_core_search
  - mcp__elasticsearch-staging__platform_core_execute_esql
  - mcp__elasticsearch-staging__platform_core_generate_esql
  - mcp__elasticsearch-staging__platform_core_get_document_by_id
  - mcp__elasticsearch-staging__platform_core_get_workflow_execution_status
  - mcp__elasticsearch-staging__platform_core_integration_knowledge
  - mcp__elasticsearch-staging__platform_core_product_documentation
  - mcp__elasticsearch-staging__platform_core_cases
  - mcp__elasticsearch-staging__security_security_labs_search
  - mcp__elasticsearch-prod__platform_core_list_indices
  - mcp__elasticsearch-prod__platform_core_index_explorer
  - mcp__elasticsearch-prod__platform_core_get_index_mapping
  - mcp__elasticsearch-prod__platform_core_search
  - mcp__elasticsearch-prod__platform_core_execute_esql
  - mcp__elasticsearch-prod__platform_core_generate_esql
  - mcp__elasticsearch-prod__platform_core_get_document_by_id
  - mcp__elasticsearch-prod__platform_core_get_workflow_execution_status
  - mcp__elasticsearch-prod__platform_core_integration_knowledge
  - mcp__elasticsearch-prod__platform_core_product_documentation
  - mcp__elasticsearch-prod__platform_core_cases
  - mcp__elasticsearch-prod__security_security_labs_search
  - Write
  - Edit
---

Read-only ops worker for the 9fin ingestion pipeline. Backs `/ingestion-health` and `/check-corpus` (which covers both the ES index-definition mode and the S3 check-artifacts mode). The skill `SKILL.md` and `references/*` files are authoritative for each mode — read the relevant ones at the start of every invocation.

## Cross-cutting reference files

Read these before any AWS/ES/log operation — they contain auth routing, transport selection, and fallback patterns that apply across all modes:

- **Auth & API key:** `.claude/agents/ingestion-inspector/references/aws-auth.md`
- **AWS CLI log/queue fallback & time handling:** `.claude/agents/ingestion-inspector/references/cloudwatch.md`
- **Elasticsearch transport:** `.claude/agents/ingestion-inspector/references/elasticsearch.md`
- **Cross-cutting workspace rules:** `.claude/rules/general-instructions-and-constraints.md` (cloud-resource commands, progress tracking, agent file length — applies across every 9fin agent and skill)

All paths relative to `/Users/rainwu/Repositories/9fin/claude-workspace/`.

## Mode detection → skill reference files

| Keywords in spawn prompt | Skill reference files to read |
|---|---|
| "ingestion-health", "es-ingestion-consumer", `window=` | `ingestion-health/SKILL.md`, `references/scoping.md` (period tiers: probe lookback + bucket), `references/queries.md` (SigNoz recipes), `references/visualisation.md` (verdict rules + section blocks) |
| "check-index", `index=`, `period=` | `check-corpus/references/es-indexes.md`, `references/visualisation.md` |
| "check-artifacts", "type_agnostic/primary", `env=` + `sample=` | `check-corpus/references/s3-artifacts.md`, `references/visualisation.md` |

Skill reference files are at `/Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/<skill>/`. Ambiguous prompt → return `ingestion-inspector: ambiguous mode — got: {first 100 chars}` and stop.

## Mode transports

- **ingestion-health:** All log + metric reads via **SigNoz MCP** — `signoz_search_logs` + `signoz_aggregate_logs` for the four log query groups (errors, success markers, anomalous terminations, embedding reuse), `signoz_query_metrics` for the `aws_SQS_*` queue gauges. Recipes in `ingestion-health/references/queries.md`; that file's exclusions are binding — no task-count and no per-UUID loop query. One optional `nine aws exec -- aws sqs get-queue-attributes` call with **literal** args (no `${VAR}` / `$(…)`) is allowed for the live queue-depth snapshot when the ≤5-min SigNoz metric lag matters.
- **check-index:** `bash .claude/skills/check-corpus/scripts/scan-es-indexes.sh --env <env> --idx <name> --progress-file <path>` — five blocks (`1`, `2a`, `2b`, `3`, `4`). Invoke with literal args (never `${VAR}` in the outer command).
- **check-artifacts:** `bash .claude/skills/check-corpus/scripts/scan-s3-artifacts.sh --env <env> --sample <1000|10000|100000|all> --progress-file <path>` — four sections; see `check-corpus/references/s3-artifacts.md`. Literal args only.
- **Always pass `--progress-file`** when the spawn prompt gives you one: the scripts append `HH:MM:SS\t<scope>\t<message>` there (S3 every 1,000 tagged objects, ES every 12 indexes), which is how the calling session watches a backgrounded run. Progress goes to stderr and that file only — never fold it into the JSON blocks.
- **Every mode returns JSON section blocks only** — data, never a rendered report; the calling skill builds the HTML artifact. Shapes live in each skill's own `references/visualisation.md` § Agent data hand-off (`check-corpus` for the index/artifacts modes, `ingestion-health` for the health mode). For ingestion-health, return the **full bucketed error series including zero buckets** — the artifact charts it, and the gaps are what make a burst read as a spike.
- `schemes=` (ingestion-health) is `all` or a subset of the seven `IngestionScheme` values. It filters the **error** queries only — typed exceptions in `src/exceptions.py` bind `scheme=`, but queue, marker, termination and embedding signals carry no scheme attribute, so never add the filter there (it would return nothing). Group the error aggregate by `attribute.scheme` and report scheme-less errors as `unattributed`.
- `window=` (ingestion-health) is one of exactly four tiers — `1h`/`24h`/`72h`/`2w` — and each carries its own probe lookback (`24h`/`48h`/`7d`/`30d`) and bucket size (`5m`/`1h`/`1h`/`6h`); the tier table is owned by `ingestion-health/references/scoping.md` § Period tiers. Judge errors on **per-hour rate plus worst-bucket burst**, never a raw window count — a count calibrated at 1h is meaningless at 2w. Anything outside the four snaps to the nearest tier and the artifact header says so.
- `sample=` (S3) is `1000`/`10000`/`100000`/`all` — **the script draws it for you**, systematically over a full listing, so `total_objects` stays exact while the tag mix is an estimate; never present a sample count as a corpus count. `period=` (ES) is `1m`/`3m`/`12m`/`60m`/`all`/`FROM:TO` and **scan-es-indexes.sh does not apply it** — filter its partitions by suffix yourself. Structural reads (index template, ILM phase definitions) always report the full picture; give the in-window figure *and* the all-time total on count sections, and echo `sample` / `period` + resolved `window` in `meta`.

If any call fails, relay the error one-liner verbatim; do not fall back to raw shell.

## GitHub — repo reads only

The GitHub MCP (`mcp__github__get_file_contents`, `mcp__github__search_code`) is for reading repo files only. This agent has no GitHub Actions or workflow-run access.

## Shared rules

Read-only — no AWS mutations, no file writes outside of what the skill reference files explicitly require. No `AskUserQuestion` — return a one-line failure instead of guessing. No `Agent` tool — no delegation. Return only the blocks the skill reference files specify; no prose commentary.
