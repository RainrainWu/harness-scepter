# Verify — the end of every run

Runs **unconditionally whenever a path wrote to Linear**, no gate, no prompt. Skip only when nothing was
written — `Discard`, `Save to scratchpad only`, or an abort before the first write. **Read-only but for the
[repairs](#repairs):** never a fresh draft, never a resolve on a thread the path didn't answer, never a second
document.

## Report format
Under `### Verification — <RFC title>`, one line per check in order, no prose: the check's bold label plus ✅,
or ❌ plus a one-line reason — `- Attribution headline ✅`.

## Shared checks
Re-read the document (`get_document`) and check against what was written:

1. **Attribution headline** — the literal first line, `> 🤖 This RFC was <verb> by Rain's Claude agent at <timestamp>.`, timestamp as captured in the write step. Exactly one.
2. **No hand-written Contents block** — Linear generates the clickable TOC from the headings; a manual list is an unclickable duplicate that drifts.
3. **Required sections present as H1**, in template order, no H1 that isn't one of them, each with its trailing parenthetical stripped (`Overview`, not `Overview (Context, Business Value)`), and a `---` rule between consecutive sections with none before the first H1 or after the last.
4. **Section specs met** — [`rfc-sections.md`](rfc-sections.md) is the authority; do not restate it here.
   Check hardest the shapes drafts get wrong: `Overview`'s paragraph cap, with no file, issue or commit named in it; `Scope`'s four H2s in order with
   `Efforts` a one-level checkbox list; one H2 per limitation, each with a figure or `(unquantified)` and none
   about work not yet done; `High-level Design` opening on a ```mermaid block with labelled edges, palette
   `classDef`s where it spans systems, `fill` never without `color`, and at most four bullets after it, no prose;
   `Outstanding Trade-offs` H2/H3 with ≥ 2 candidates and no Pros/Cons list over three one-liners.
5. **RACI vertical, cells empty** — `Role` heading the first column, the four roles as rows, one column per workstream, every people cell blank. Not `TBD`, not transposed.
6. **References flat and ordered** — one list under the H1, **no H2 buckets**, ordered Linear → 9fin internal → external, every entry a link whose text says what it is with no annotation trailing it.
7. **No `@`-mentions, no stray emoji** — the headline 🤖 and the ⚠️ opening each open-question line are the only ones.
8. **Document URL resolves**, and its `icon` is `Claude` — `get_document` returns the field, so read it rather than inferring it.

## Initiation-only
9. **Parented to the source issue** — `issue` is the AIH ticket it came from.
10. **No section empty**, and none added the issue didn't ask for.
11. **Ungrounded sections declared** — one `> ⚠️ **Open question** — …` line, ⚠️ and bold label both present, not invented content.
12. **Source issue advanced** — `In Progress` if it was `backlog` or `unstarted` before the write; untouched if it was already `started`, `completed`, `canceled` or `duplicate`.

## Refinement-only
Re-read comments with `list_comments` to prove the replies landed. This path never resolves.

9. **Headline verb** reads `refined`, replaced not appended.
10. **Every thread Rain authored is answered** — exactly one 🤖-prefixed reply each. Threads stay unresolved by design; Rain clears them.
11. **No one else's thread touched** — no reply, no resolve, nothing in `Changes` traceable only to one.
12. **Every `🤖 Addressed` is true**; every `🤖 Not adopted` carries a reason.
13. **Threads that arrived resolved are untouched.**

## Repairs
The only writes permitted, each followed by a re-check of that item:

| failure | repair |
|---|---|
| A required section missing or empty | `save_document` with the `id` and a `patch` inserting it at its template position — never re-create the document |
| A hand-written Contents block is present | One `patch` deleting it — the generated TOC replaces it |
| `icon` is `null` or anything but `Claude` | `save_document` with the `id` and `icon: Claude`, nothing else |
| Source issue still unstarted after a successful document write | `save_issue` to `In Progress`, nothing else. Never touch a `started`, `completed` or `canceled` issue |
| `🤖 Addressed` naming a change that isn't there | Land it with a follow-up `patch`, or edit that reply (`save_comment` with its `id`) down to `🤖 Not adopted — <reason>`. A false claim must not stand |
| Two or more sections missing | Stop patching. Report, hand back for a redraft, re-gate |
| A thread Rain authored has no reply | One `save_comment` on that root, nothing else. Never delete a reply, never retry blind |

## Closing line
The document URL, the issue it hangs off, and — on refinement — counts of threads answered, addressed vs not
adopted. Nothing else.
