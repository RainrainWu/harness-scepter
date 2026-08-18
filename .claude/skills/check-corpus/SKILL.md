---
name: check-corpus
description: Report the big-picture distribution of 9fin documents in one environment (staging or production) across two storage layers — the **S3 ingestion bucket** (`type_agnostic/primary/` object count broken down by `document_type` × `document_sub_type` from S3 object tags) and/or the **live Elasticsearch index definition** (deployed index template, ILM lifecycle, partitioning strategy, data volume by year). Asks the scope up front — which environment, which layer(s), how many S3 objects to sample (1K / 10K / 100K / all), what ES time window (last month / quarter / year / 5 years / full period), which type-agnostic scheme (`primary`, `primary_private`, or `primary_tenant`), and which visualisation sections — then publishes the result as a designed HTML artifact rather than chat tables. Delegates the live reads to the read-only `ingestion-inspector` subagent in the background. ES coverage is the `type_agnostic` collection only; component templates are out of scope beyond a count. Triggers when the user runs `/check-corpus`, or asks things like "check the index definition", "what's in the ingestion S3 bucket", "how many artifacts are stored", "show me the artifact breakdown by document type", "how many articles vs transcripts", "what's the ILM policy on the private scheme", "how is this index partitioned", "what percentage of our data is from each year", "show me the index template", "where are our documents".
allowed-tools:
  - Agent
  - AskUserQuestion
  - Skill
  - Artifact
  - Write
  - Read
  - Bash(bash .claude/skills/check-corpus/scripts/scan-es-indexes.sh:*)
  - Bash(bash .claude/skills/check-corpus/scripts/scan-s3-artifacts.sh:*)
  - Bash(nine aws exec:*)
  - Bash(aws s3api:*)
  - Bash(jq:*)
  - Bash(date:*)
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 10.0.0
  category: ops
  tags: [observability, elasticsearch, index-template, ilm, s3, ingestion, artifacts, document-type, artifact, dataviz]
---

# Check Corpus

Answer "where do our documents live, and how are they distributed?" for **one** environment, across either or both
storage layers, as a **published HTML artifact**. Read-only throughout.

- **S3 artifacts** — an **exact** object total for `type_agnostic/primary/` from a full listing, plus a
  `document_type` × `document_sub_type` mix **estimated** from a systematic sample of object tags.
- **ES indexes** — one index as deployed **right now** (live, not Terraform): template, ILM phases + volume,
  partitioning, % of volume per year; collection is fixed to `type_agnostic` and the scheme picks the index.

## Critical rules

1. **The deliverable is an artifact, not chat tables** — chat gets the URL, one summary sentence per scope, and
   any agent error verbatim.
2. **This session never runs the scripts** (Step 2) — it scopes, delegates, and composes.
3. **Agents return data, not prose** — the JSON blocks in
   [visualisation.md § 4](references/visualisation.md#4-agent-data-hand-off).
4. **Read-only** — `GET`s, listings, tag reads; object content is never downloaded. Never propose mutating a
   template, policy, index, or object.

## Step 1 — Scope the run

Resolve layer + env, then each layer's own scope — **sample size** for S3, **period** + **index** + **sections**
for ES — per [scoping.md](references/scoping.md), which owns the `$ARGUMENTS` pre-parse, both `AskUserQuestion`
batches, and both scope tables. They differ on purpose: S3 is bounded by how many objects to tag (one API call
each), ES by which partitions to read (flat cost) — never offer a period for S3 or a sample for ES. One env per
run, no silent default; nothing selected for Layer ⇒ `Nothing to check.` and end the turn.

## Step 2 — Delegate to `ingestion-inspector`, in the background

**Every live read belongs to the subagent, never to this session.** One **independent** `Agent` call per selected
scope — `subagent_type: ingestion-inspector`, `run_in_background: true`, **all in one message** so both run
concurrently with no dependency between them. Then send a one-line ack naming what's running and **end the turn**:
do not poll, wait, or block. Each completion notification brings you back; Step 3 runs when the last one lands.

- **S3** — `description`: `S3 artifact breakdown ({env})` · `prompt`: `Run check-artifacts mode for env={env},
  sample={sample}, progress-file={scratch}/progress-s3.log — return the s3-artifacts JSON block, data only.`
- **ES** — `description`: `Check index {idx} @ {env}` · `prompt`: `Run check-index mode for env={env}, index={idx},
  period={period}, progress-file={scratch}/progress-es.log — return the JSON blocks for {section ids}, data only.`

The agent owns the script invocations and the JSON shape. `{sample}` is `1000`/`10000`/`100000`/`all`, `{period}`
is `1m`/`3m`/`12m`/`60m`/`all`/`FROM:TO`. **Progress files are how a backgrounded run stays visible** — S3 appends
a line every 1,000 tagged objects, ES every 12 indexes; if Rain asks for status mid-run, `Read` them rather than
messaging the agents. **Only if the `Agent` call itself errors** may this session run a script inline, saying so.

## Step 3 — Build and publish

**Wait for every spawned agent** — one artifact covers all scopes, so this is the only barrier; if one scope fails
and another succeeds, still build, rendering the failed sections with their verbatim error. **Load
`artifact-design`** (+ `dataviz` when a section charts — both mandatory), compose per
[visualisation.md](references/visualisation.md), which specifies every section's tiles, chart, columns, takeaway,
order, sorting, truncation, and empty states — invent nothing it omits. `Write` to the scratchpad, publish with
`Artifact` (`favicon: 📚`, short noun-phrase `<title>`, one-sentence `description`); same env+index reuses the path
and republishes to the same URL, a different env or index takes a new one. Then offer, never run unprompted: raw
JSON of a section · the other env as a drift comparison · the other index.

## Troubleshooting

Failure modes live with the two fetch references (bucket/endpoint maps, sampling, batching, the four ES reads):
[es-indexes.md § Traps](references/es-indexes.md#traps-and-failure-modes) covers auth, VPN, 401/403 and an empty
template; [s3-artifacts.md § Cost](references/s3-artifacts.md#cost-and-failure-modes) covers empty listings, tag
reads, and slow samples. Relay each one-liner verbatim and render the section with its error rather than dropping
it. A run that looks stalled is answered from its progress file, not by re-spawning. A size-rejected publish hits
the 16 MB cap — tighten to `visualisation.md`'s truncation rules instead of dropping a section.
