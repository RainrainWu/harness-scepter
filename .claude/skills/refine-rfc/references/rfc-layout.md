# RFC document layout

**How an RFC is organised and presented — never what a section says.** Order, heading levels, notation.
Content and length live in [`rfc-sections.md`](rfc-sections.md); the checks in [`verify.md`](verify.md).

## Order
1. **Attribution headline**, the literal first line: `> 🤖 This RFC was initiated by Rain's Claude agent at
   <timestamp>.` — verb `refined` on the refinement path, timestamp from `london-timestamp.sh`
   ([`linear-api.md`](linear-api.md)). Replaced, never appended: exactly one exists. It doubles as the timeline
   cursor — comments after it were raised since the last pass.
2. **Sections**, each an H1, same order, separated by a `---` rule.

No document title heading — Linear renders the title separately, so repeating it wastes the first screen.

## Document icon
**`icon: Claude` on every write**, matching the "Agentic RFC Template" so a generated RFC is recognisable in a
document list. `save_document` takes an icon *name* or emoji code (`:eagle:`), never raw Unicode. Set it on
create **and** refinement — `get_document` returns `icon` and a document predating this rule comes back
`null`, so refinement is how it acquires one. Leave `color` unset; the template sets none.

## Navigation is Linear's job
**Linear renders the table of contents itself** — automatically, in any document with two or more headings, each
entry clickable ([changelog, 2024-04-24](https://linear.app/changelog/2024-04-24-editor-improvements)), so the
H1s *are* the navigation. **Never hand-roll a `**Contents**` list:** a per-heading URL comes only from hovering
*Copy link* and is neither constructible at write time nor exposed by the API, so a manual one cannot be clickable — and it drifts on any rename.

## Separators
Blank line, `---`, blank line, then the next H1, so a long RFC reads as distinct blocks rather than one wall
of text. Between sections **only**: not before the first H1, which the headline already separates, nor after
the last, and never inside a section to divide H2s or H3s — one needing internal rules is too long, and the
fix is the length cap. On refinement a `patch` inserting or removing a section carries its rule **in the same
op**; a stray or doubled rule fails as surely as a missing one.

## Heading levels
- **H1** — the template sections, and nothing else, which keeps the generated TOC clean. **Strip a trailing
  parenthetical from the title** — `Scope (Assumptions)` → `Scope` — since it is the template's hint at what
  the section covers, not part of the name. Only a trailing `(…)` goes, never anything inside the name.
- **H2** — subsections. `Scope` uses exactly four (see [`rfc-sections.md`](rfc-sections.md));
  `Technical Limitations` one per limitation; `Outstanding Trade-offs & Decisions` one per decision;
  `References` none.
- **H3** — the floor, reached only by trade-off candidates. A section needing H4 is its own document.

## Notation
**Diagrams** — Linear renders a fenced ```mermaid block natively, so a diagram is a first-class choice
wherever flow, sequence or state beats a paragraph; keep it readable without panning.

**Table > list > paragraph** — the densest form the content allows: a table when items are parallel and share
attributes, a list when parallel without them, prose only for argument that flows. A paragraph that enumerates
should have been a table, a one-row table a sentence; a shape [`rfc-sections.md`](rfc-sections.md) fixes wins.
**Fill the width the page gives a table.** Markdown carries no width attribute, so content is the only lever:
one column per thing actually being compared, and every cell a phrase rather than a paragraph. Two narrow
columns of short values waste the page — add the columns that earn the width, or drop to a list. Never pad a
cell to stretch it.

**Diagram colour** — by the system that operates the node; the palette and its rules are
[`diagram-palette.md`](diagram-palette.md).

**Ungrounded content** — one `> ⚠️ **Open question** — …` line, never invented prose; the ⚠️ and the bold label
are both required, since an unresolved point must be visible to a skimming reader. Never the literal `TBD`. On
refinement a superseded point keeps its original text plus `> Considered, not adopted — <reason>`.

**Length** — [`rfc-sections.md`](rfc-sections.md) fixes a shape for most sections; where it does not, two to five sentences. No restating the heading, no scene-setting.

**Emoji** — two, both structural: the 🤖 in the headline and the ⚠️ opening an open-question line. No others.
