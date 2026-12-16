# Decisions and trade-offs

Type: Practice

Read before recommending or recording a decision, and when comparing options.

## Principles

- Simplicity first: the simplest design that meets the stated goals wins. Every added component,
  abstraction or option needs a requirement behind it.
- Check the premise before the plan: test the problem and the riskiest assumption cheaply (a
  disposable prototype with a paired evaluation) before weeks of build, and let the result kill it.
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

## Records

Record each significant decision with its context, the options considered, the decision and its
date, the rationale, the consequences (including what it rules out), and what would make it worth
revisiting. The full record goes in your result or the design document; memory keeps only its one
line in decisions.md. Keep records short, dated and linked from the areas they affect. Never rewrite
an old record; supersede it with a new one.

Pitfalls:
- Premature abstraction: generalizing before the second real use case.

## Quality attributes and trade-off analysis

- Address scalability, reliability, security, maintainability, operability and cost where the
  design carries risk. Design for the load you have evidence for, not hypothetical scale, and price
  the next step up.
- Never place a stateful store inside a deployment unit, because an upgrade, redeploy or teardown
  can destroy its data.
- Security, at every trust boundary:
  - Fail closed: where a predicate is the only access control, unknown, missing or empty values
    mean deny; a comparison over a missing value, or a branch that returns nothing only because a
    value is empty, allows by default. Find such comparisons by pattern across the codebase, not one
    instance at a time.
  - Verify identity once from signed evidence, then exchange it at each hop for a short-lived token
    for one audience. Never forward tokens or trust unsigned headers.
  - Reuse code, not its security posture: logic that is safe behind per-request authorization can
    leak once its data is indexed or exposed for broad querying.
- Operability: say who responds when it breaks. Alert only when someone must act, and route alerts
  by the ownership data teams already maintain, with a default owner.
- Verification, matched to the cost of a bug:
  - A concurrent or distributed protocol where an interleaving bug is costly (locking, leader
    election, exactly-once processing, multi-step state across services): prefer a formal,
    model-checked specification of the protocol before building it, unless the protocol is a
    well-proven one used unchanged.
  - A distributed component whose failures are hard to reproduce: prefer simulation tests that
    replay the same faults and orderings on every run, unless the failures reproduce reliably.
  - An assumption whose violation would corrupt data: a runtime assertion or invariant at the point
    it must hold.
  - Machine-checked proofs are out of scope for product design.
- Compare options in a table against the attributes the goals care about, with the reason behind
  every rating, and name the attribute you are trading away.
