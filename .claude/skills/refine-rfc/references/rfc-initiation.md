# Path — RFC initiation

No document yet: a template issue whose brief says `existing doc: none`, or a freeform prompt. Ends with a new
document parented to the source issue, or with nothing written. **collect context → create → verify.**

## 1 — Collect the context
The brief ([`architect-brief.md`](architect-brief.md)) must cover all four answered inputs: `RFC Title`
(verbatim, becomes the document title), `Prompts` (the spec for *what to argue*, not a style hint),
`Outstanding Trade-offs & Decisions` (the decisions Rain has already framed — the starting set for that
section), and `References` (each resolved and annotated, dead ones marked, `Images` pulled).

"A clear picture" is testable: per checked section the brief gives what the code supports, what is only
assumed, and what is missing. If a section has none of the three, or a reference was never opened,
`SendMessage` the architect and wait — a fabricated section is worse than an open question.

Step 2.5's answers ride in the same file, appended as `## Clarifications — answered` — the editor reads them
there, never from its prompt. A `left open` answer is settled work rather than a gap: it becomes exactly one
`> ⚠️ **Open question** — …` line in its section, and must not be back-filled with invented content.

Confirm the route signal still reads `existing doc: none`. If it doesn't, switch to
[`rfc-refinement.md`](rfc-refinement.md); never create a second document for the same work.

## 2 — Create
One `Agent` call — `subagent_type: rfc-editor`, `run_in_background: true`, **draft only, no write on this
pass**:

| pass | value |
|---|---|
| mode | `initiate` |
| brief | the Stage 1 scratchpad **path**, never a paraphrase |
| title | `RFC Title`, verbatim |
| sections | the checked `Required Sections`, in template order, trailing parenthetical stripped |
| layout | [`rfc-layout.md`](rfc-layout.md) |
| section specs | [`rfc-sections.md`](rfc-sections.md) — what each section must say, and its length cap |
| save target | the source issue identifier — or, for a freeform prompt, the brief's 3 candidates |
| steering | Rain's own words |
| tone | read one recent sibling RFC (`list_documents` → `get_document`) in the same project before settling on voice |

Then the shared gate (SKILL.md § The gate). Here `Post` performs two writes **in this order**:

1. **Document** — capture the timestamp with `london-timestamp.sh` ([`linear-api.md`](linear-api.md)), then
   `save_document` with `title`, the full `content`, **`icon: Claude`**
   ([`rfc-layout.md`](rfc-layout.md#document-icon)), and **`issue: <AIH-123>`** as the parent — that parenting
   *is* the link to the ticket, so there is no attachment call. Only a freeform prompt with no issue needs a
   `project` / `initiative` parent instead: ask, offering the brief's candidates plus `Other`, never guess.
2. **Issue status** — `save_issue` the source issue to **`In Progress`**, and only when it currently sits in a
   `backlog` or `unstarted` state (on AIH: `Backlog`, `Todo`). Anything already `started`, `completed`,
   `canceled` or `duplicate` is left as it is — writing the RFC never moves an issue backwards. Skipped for a
   freeform prompt with no issue, and never attempted when the document write failed.

## 3 — Verify
Execute [`verify.md`](verify.md) — it runs unconditionally now that the document was created, prints its
boolean-only block, and makes only the repairs listed there. Nothing else happens in this step.

## Failure modes
| Situation | Action |
|---|---|
| Issue isn't from the template (no `Required Sections`) | Gate: `Draft all seven sections` / `Pick sections now` (`multiSelect: true` over the seven) / `Cancel` |
| A required section has no supporting context | One `> ⚠️ **Open question** — …` line; never invent content; name it in the relay |
| No save target and no candidates | Ask via `Other`; if still unknown, offer `Save to scratchpad only` |
| `save_document` rejects the parent | Report verbatim; retry once with the identifier exactly as Linear returned it; never silently fall back to a project parent |
| `save_document` fails | Report verbatim; the draft stays in chat; offer the scratchpad path for a manual paste |
| `save_issue` fails | Report verbatim; the document stands — say plainly that the status was not advanced |
| Editor returns prose instead of a document body | Send it back once via `SendMessage`; if it repeats, stop and show what came back |
