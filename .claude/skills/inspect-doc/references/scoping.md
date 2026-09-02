# Scoping — resolve the document before fetching

**env**, **scheme** and **identifier**. All three required, none guessable, and any one wrong
produces a confident answer about the wrong document. Never run two envs, and never fall back from
one to the other — "not in staging" is an answer, not a reason to try prod.

## 1. Pre-parse `$ARGUMENTS`

Lowercase; take what's answered, ask only for the rest.

| Token | Sets |
|---|---|
| `staging` · `prod` / `production` | env |
| `primary` · `primary_private` · `primary_tenant` | scheme |
| a bare UUID (8-4-4-4-12 hex) | identifier, form `document_uuid` |
| a string containing `type_agnostic/` | identifier, form `s3_key` |
| `24h` · `7d` · `30d` | log lookback (default `24h`) |

A bare UUID is the common case, leaving only env and scheme to ask.

## 2. Ask what's left

One `AskUserQuestion` covers it — three questions at most.

- **Env** — `staging` · `production`. No default; a wrong env is the most expensive mistake here,
  because every downstream reading still looks plausible.
- **Scheme** — `primary` · `primary_private` · `primary_tenant`. Sets both the S3 prefix and the ES
  index, so it cannot be inferred from the identifier.
- **Identifier** — only if `$ARGUMENTS` carried none. Say which forms are accepted.

`type_agnostic` is the only supported collection — fixed, not asked. Another collection is out of
scope; say so rather than attempting it.

## 3. Identifier forms

| Form | Resolves to |
|---|---|
| `document_uuid` | ES term query on `document_uuid`; S3 key derived from scheme + uuid |
| `s3_key` | S3 head directly; `document_uuid` read back from the key or tags |

Record which form was given — it changes what "not found" means.

- **An `s3_key` whose prefix contradicts the chosen scheme** is a mis-prefixed object and a real
  ingestion bug. Report it; do not silently switch scheme.
- **A UUID matching nothing** ⇒ `NOT INGESTED`, stating the exact index and prefix searched, so the
  user can tell "wrong env" from "genuinely absent".
- **A UUID matching several documents** ⇒ list them and ask; an arbitrary pick produces an authoritative-looking verdict about a document nobody meant.

## 4. What gets passed to the agent

```
env · scheme · alias=type_agnostic-<scheme>-alias · prefix=type_agnostic/<scheme>/
identifier_form · identifier · log_window
```

The agent resolves the concrete **bucket name** itself from the env — a hardcoded name that 404s
reads as `NOT INGESTED`, which is a wrong verdict rather than a failed read.

## 5. Edge cases

- **Scheme absent in that env** — an empty index/alias lookup. Say so and stop; do not retry another.
- **A legacy typed document** (public/private pdfs, not type-agnostic) — out of scope. Name the
  collection it appears to belong to rather than reporting `NOT INGESTED`.
- **Env given, scheme not, document in exactly one scheme** — still ask. Probing all three costs
  three times the reads and invites the ambiguity case above.
