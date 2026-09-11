# Stage 1 — the context brief (`arch-designer`)

## The call
One `Agent` call — `subagent_type: arch-designer`, `run_in_background: true`. Ack in one line and **end the
turn**; the task notification resumes the flow. Never inline, never two architects per invocation. Pass the
mode, the identifier, Rain's verbatim steering, and the path it writes and returns — `<scratchpad>/rfc-context-<identifier>-<timestamp>.md`.

## Always in the brief
- **Route signal, first line** — `existing doc: <url>` or `existing doc: none`, from a `list_documents` search
  on the RFC title plus the issue's own links. The orchestrator routes on it: never hedge or omit it.
- **Grounded vs assumed**, kept apart. Anything the code doesn't support is named an assumption.
- **Open questions** the design hasn't settled, and **`## Clarifications`** ([below](#clarifications)) — emit that heading even when empty.
- **Two-bucket reference list** closing the brief — *from the issue* (each `References` entry with resolution
  status) and *collected while verifying* (modules, PRs, prior RFCs, vendor docs), each annotated with the one
  decision it supports. Load-bearing only: a file opened along the way is not a reference.

## Template mode — an AIH issue from the "Agentic RFC Template"
- **The form is six fields:** `RFC Title`, `Prompts`, `Required Sections`, `Outstanding Trade-offs &
  Decisions`, `References`, `Images` — first three required, rest optional. An unrecognised or missing field
  means the template moved: report it verbatim rather than working around it.
- `get_issue`, then treat the answers as the spec: `Prompts` as the ask; the checked `Required Sections`
  verbatim; the `Outstanding Trade-offs & Decisions` textarea as decisions Rain has **already framed** (carry
  each through, never swap in one you prefer); every `References` entry resolved (URL → `WebFetch`, repo path →
  `Read`, Linear id → `get_issue` / `get_document`, PR → GitHub tools), dead ones marked; `Images` via
  `extract_images` / `get_attachment`.
- **Readiness per checked section**: what the code supports, what is only assumed, what is missing.

## Refine mode — an existing document
- Read the body (`get_document`) and every comment (`list_comments`) **in parallel**; `documentId` accepts the
  URL slug. The payload is `id`, `body`, `createdAt`, `updatedAt`, `parentId`, `resolvedAt`, `quotedText`, `author`, `onBehalfOf` and nothing else, so disposition comes from the text.
- Cluster comments by the section they hit; mark each accepted / contested / rejected-with-reason and name who
  raised it. `quotedText` is an inline anchor; null is a top-level thread.
- **The work list is every thread Rain authored** — `list_comments` carries `author`, so selection needs no
  GraphQL and no keychain key. Record per thread the root id, `author`, `quotedText`, `resolvedAt` and what it
  asks. Cluster anyone else's threads for context and mark them context-only.
- Record `resolvedAt` per thread. Non-null means a human settled it: report it, exclude it, never reopen it.
- Verify the document's technical claims against the code and say which fail.

## Initiate mode, no template issue
Identify repos, modules, the owning layer, extendable interfaces and blast radius from the prompt alone, and
propose the 3 likeliest save locations (`list_projects` / `list_initiatives`, recent activity).

## Clarifications
Unclear areas the orchestrator asks about **before** drafting. Distinct from **Open questions**: an open
question is left unsettled on purpose and ships as such; a clarification is one Rain settles in a single answer
that changes the draft. If the code settles it, it is grounded instead. At most **4** (the `AskUserQuestion`
ceiling), ordered by how much the draft changes on the answer, one `###` per question in exactly this shape:

```
### <the question, worded as Rain will be asked it>
- **header:** <= 12 chars, for the question chip
- **recommended:** <the option you would pick> — <why, citing the code or reference that backs it>
- **alternative:** <a genuinely different option> — <its cost>
- **alternative:** <a third, only if it is not a strawman> — <its cost>
- **if left open:** <the exact `> ⚠️ **Open question** — …` line that ships, and the section it lands in>
```

Every entry needs a real recommendation with a reason — neither "unclear, you decide" nor a coin-flip between two
options you haven't weighed. Anything past the 4th stays in **Open questions**; never manufacture one to fill the block — no unclear areas means the heading with `none` under it.

## Relay, then failures
One paragraph: mode, RFC title, required sections, references resolved out of total, unverified claims, how many clarifications you raise, and the route signal. Then continue to the delegate step.

- Identifier unresolved → report verbatim and offer the picker; never guess a different ticket.
- `reactions` exits non-zero → say so and stop before drafting. Without the selector there is no work list.
