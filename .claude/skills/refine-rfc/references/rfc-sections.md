# What goes in each section

**Content only — never layout or styling.** [`rfc-layout.md`](rfc-layout.md) owns order, heading levels and
notation; a length here overrides it. Headings below use the template's full option names; the H1 drops the parenthetical.

## Overview (Context, Business Value)
**2–3 paragraphs, hard cap** — likely the only section read, so it must stand alone. In order: **the need**
(the product requirement, or the team's pain point); **the value** (why it is worth doing and what business or
technical benefit it brings, weighable from outside the team — none? say so in a clause, never manufacture one);
**the path** (one line on how we get there from today's system). **Never name a file, a Linear issue or a commit here** — specifics belong below and in `References`.

## Scope (Assumptions)
**Four H2 subsections, in this order, no others:**

- **Preconditions** — the situation you build into: the infra paved road you inherit, another team's support for
  a critical dependency, a third-party product to be bought or adopted. External givens, **not your own finished work**, which is an Effort.
- **Assumptions** — product and business logic taken as unchanged (a retention period holding, volumes staying
  flat), each stated *as* an assumption and never smuggled in as fact.
- **Efforts** — **all** the workloads the design implies, as a **checkbox list** (`- [ ]`) shipped unticked (a
  tick does not survive `save_document`), named at area or task level and including parts already done. Nest one
  level where a workload decomposes, never deeper. No tech detail, no file, commit or link reference, no status.
- **Out of Scope** — an ambiguity the system raises that you want settled as excluded, or future work that can
  follow once the core ships. Name it so a reviewer doesn't ask for it.

## Technical Limitations
**One H2 per limitation, titled with its topic** — cited by name, not a number that shifts on insertion. Under
each: the limit, its **figure with units** — or `(unquantified)`, never invented, an estimate carrying its basis
("≈200 ms, staging 2026-09-01") — and its source: code, config, quota, SLA. **Most binding first**, only limits this design touches. Two exclusions:

- **Unsourced.** Not in code, config, a contract or a vendor doc? It is an assumption, and `Scope` owns it.
- **Not-yet-built** — `suspend: true`, a commented-out resource, `resources: []`, unwritten Terraform, an
  uncreated SSM parameter: current *state*, so `Scope` → `Preconditions` or the rollout owns it. **The test —
  still true the day this ships?** Atomic secret sync yes, "six of eight keys missing" no; keep the mechanism.

## High-level Design (Architecture)
**Open with a ```mermaid diagram, before any prose** — a `flowchart` for components and boundaries, or
`sequenceDiagram` / `stateDiagram` when order or state is the point; two is usually one too many. **Label
every edge** (`writes`, `polls every 30s`, `on failure → DLQ`); a box saying no more than the sentence above
it gets cut. **Colour nodes by system** per [`diagram-palette.md`](diagram-palette.md).

Then **at most four bullets, never prose** — one per group or layer of components in the diagram, each in a
line, plus the critical dependencies or interactions between them. Four is a ceiling, not a target. A rollout
plan is no longer a separate paragraph; fold it into one bullet only when load-bearing. **Failure behaviour
and blast radius stay excluded** — a binding limit goes to `Technical Limitations`, a risk to the trade-offs.

## Outstanding Trade-offs & Decisions
**H2 per decision as the question being settled, H3 per candidate, `**Pros**` / `**Cons**` bulleted** — the section the H3 floor exists for.

- **The template's field of the same name is the starting set.** Each decision Rain framed gets its own H2 in
  his order; add one the code exposed and he missed, never drop or rephrase one of his.
- **Two candidates minimum**; "do nothing" counts. A single candidate is a design choice, not a trade-off.
- **Three items maximum per list, one line each** — the cap forces the three that decide it.
- **One line after the last candidate**: which won and why, or that it is still open — with no owner name.

## RACI Matrix
The table and nothing else, **vertical**: `Role` heads the first column with `Responsible` / `Accountable` /
`Consulted` / `Informed` as its rows, one further column per workstream. **Every people cell stays empty for
Rain** — never a name, a handle, or `TBD`. A workstream you cannot name has not been decided; drop the column.

## References
**One flat list — no H2 buckets, no group labels.** Order carries the grouping, nearest the work first: Linear
(issue, parent, project, related tickets), then 9fin internal (repos, PRs, code paths, dashboards), then external.

**The link text is the description** — one bullet per entry and nothing after it: no gloss, no annotation of what
it supports; if the text can't convey what the thing is, rewrite the text. Still nothing unopened, nothing backing no decision; the brief's annotated list is working material — never copy its shape.
