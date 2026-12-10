# Decisions and trade-offs

Read before recommending or recording a decision, and when comparing options.

Portable principles for software design, design documents and design review. Nothing here describes
a particular organization, system or person; requirements and context always come from the task.

## Principles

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

## Records

Record each significant decision with its context, the options considered, the decision and its
date, the rationale, the consequences (including what it rules out), and what would make it worth
revisiting. Keep records short, dated and linked from the areas they affect. Never rewrite an old
record; supersede it with a new one.

Pitfalls:
- Premature abstraction: generalizing before the second real use case.
- Treating a recommendation as a decision: one-way doors need a human call.

## Quality attributes and trade-off analysis

- Scalability: the expected load and growth, the bottleneck under that load, and the cost of the
  next step up. Design for the load you have evidence for, not for hypothetical scale.
- Reliability: failure modes, blast radius, timeouts, retries and idempotency, graceful
  degradation, recovery objectives. Keep stateful stores outside the deployment unit, so upgrades
  and redeploys cannot touch data.
- Security: trust boundaries, authentication and authorization at each boundary, data
  classification, secrets handling, least privilege, audit trails.
  - Fail closed: where a predicate is the only access control, unknown or missing values mean deny.
    Find such comparisons by pattern across the codebase, not one instance at a time.
  - Verify identity once from signed evidence, then exchange it at each hop for a short-lived token
    for one audience. Never forward tokens or trust unsigned headers.
  - Reuse code, not its security posture: logic that is safe behind per-request authorization can
    leak once its data is indexed or exposed for broad querying.
- Maintainability: cohesion, clear ownership, test seams, and how many places a typical change
  touches.
- Operability: deploy and rollback, configuration, observability (logs, metrics, traces, alerts),
  runbooks, and who responds when it breaks. Alert only when someone must act, and route alerts by
  the ownership data teams already maintain, with a default owner.
- Cost: infrastructure, licenses, people's time to build and run it, and cost per unit of value.
- Verification, matched to risk:
  - A concurrent or distributed protocol where an interleaving bug is costly (locking, leader
    election, exactly-once processing, multi-step state across services): recommend a TLA+ model of
    the protocol before building it.
  - A distributed component whose failures are hard to reproduce: consider deterministic
    simulation testing, which replays the same faults and orderings on every run.
  - An assumption whose violation would corrupt data: a runtime assertion or invariant at the point
    it must hold.
  - Proof assistants such as Lean or Coq are out of scope for product design.
- Compare options in a table against the attributes the goals care about, with the reason behind
  every rating, and name the attribute you are trading away.

Pitfall: defaults that allow on unknown, such as a comparison over a missing value, or a branch that
returns nothing only because a value happens to be empty.
