# Decision making

Portable principles for software design, design documents and design review. Nothing here describes
a particular organization, system or person; requirements and context always come from the task.

## Decision principles

- Simplicity first: the simplest design that meets the stated goals wins. Every added component,
  abstraction or option needs a requirement behind it.
- Check the premise before the plan: confirm the problem and the riskiest assumption with a short,
  disposable prototype and a paired evaluation, and treat the result as a kill gate before weeks of
  production build.
- Reversibility: one-way doors (data formats and schemas, public interfaces, data ownership, vendor
  or platform commitments, deletions) deserve slow, evidence-heavy decisions and a human call;
  two-way doors deserve speed. Turn one-way doors into two-way doors where you can, with flags,
  adapters, dual writes or versioned contracts.
- Cost of change: weigh building it, migrating to it, running it and changing it later. The cheapest
  design to build is often not the cheapest to own.
- Explicit trade-offs tied to product goals: say what each option gives up and which goal justifies
  the cost. A trade-off nobody stated is a decision nobody made.
- Keep the hard-to-change contract (interface, identifiers, data model) separate from the swappable
  implementation behind it.
- Decide at the last responsible moment, but write down the decision, its date and what would
  reopen it.

## Decision records

Record each significant decision with its context, the options considered, the decision and its
date, the rationale, the consequences (including what it rules out), and what would make it worth
revisiting. Keep records short, dated and linked from the areas they affect. Never rewrite an old
record; supersede it with a new one.
