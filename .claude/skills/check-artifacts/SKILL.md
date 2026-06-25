---
name: check-artifacts
description: Report what's stored in the 9fin S3 ingestion bucket (`elasticsearch-ingestion-staging` or `elasticsearch-ingestion-prod`) under the `type_agnostic/primary/` prefix — total object count plus a breakdown by `document_type` and `document_sub_type` (read from S3 object tags), with counts and percentages in a table. Asks for environment first. Triggers when the user runs `/check-artifacts`, or asks things like "what's in the ingestion S3 bucket", "how many artifacts are stored", "show me the artifact breakdown by document type", "what documents are under type_agnostic primary", "how many articles vs transcripts in S3".
allowed-tools:
  - Agent
  - AskUserQuestion
  - Bash(nine aws exec:*)
  - Bash(aws s3api:*)
  - Bash(jq:*)
  - Bash(date:*)
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 1.0.0
  category: ops
  tags: [s3, ingestion, artifacts, document-type, type-agnostic]
---

# Check Artifacts

## Purpose

Answer "what is in `type_agnostic/primary/` in the ingestion S3 bucket, broken down by `document_type` and `document_sub_type`?" for **one** environment. Read-only — no AWS state changes, no files written.

Key structure: `type_agnostic/primary/{uuid}.gzip` (flat — no directory hierarchy encoding type).
`document_type` and `document_sub_type` live in S3 object tags set by the ingestion pipeline
(see `search-infra-connector/src/externals/s3.py` — `__tag_type_agnostic_document`).

## Critical rules

1. **Delegate all S3 work to the `ingestion-inspector` agent.** The main thread resolves the env, spawns `ingestion-inspector` (artifacts mode) with `run_in_background: true`, then ends its turn. The agent handles counting and tag sampling; the main thread relays its report verbatim when it completes.
2. **Ask for env first.** Run against **one** env per invocation — never both. If `$ARGUMENTS` doesn't name an env, call `AskUserQuestion` once with options `[staging, production]`. There is no sensible default.
3. **Relay verbatim.** Don't reformat or summarize the agent's return.

## Instructions

### Step 1 (main thread): Resolve env

Parse `$ARGUMENTS` (lowercased):
- `staging` → env = `staging`
- `prod` / `production` → env = `production`

If neither token is present, call `AskUserQuestion` once:

```yaml
question: Which environment should I check artifacts for?
options:
  - staging
  - production
```

### Step 2 (main thread): Spawn the background subagent

Call the `Agent` tool with:
- `subagent_type: ingestion-inspector`
- `run_in_background: true`
- `description`: `S3 artifact breakdown ({env})`
- `prompt`: `Run check-artifacts mode for env={env}.`

After spawning, send one short message: `Kicked off S3 artifact check ({env}) — I'll relay the breakdown when it lands.` Then end the turn.

### Step 3 (main thread, on subagent completion): Relay the report

When the harness notifies you the background subagent has finished, relay its return message **verbatim**. Don't reformat, summarize, or annotate.
