# System design

Type: Practice

Read when drawing component and data boundaries, when planning migration, rollout and rollback, and
when breaking work into tickets.

## Boundaries

- Cohesion: things that change together live together.
- Coupling: depend on contracts, not internals; avoid shared databases and shared mutable state
  across components.
- Interface contracts: explicit schemas, versioning and compatibility rules, error semantics,
  timeouts and limits, and a named owner for the contract.
- Data ownership: shared data has exactly one writer, which enforces validity once behind one
  contract, with write credentials bound to that deployment. Others read through the owner's
  interface or a published copy, never through its storage.
- Events: trigger side effects with deliberate, attributable messages from the producer, not with
  storage events that replication, lifecycle rules and stray writes also emit.
- Messages carry identifiers, not state. Consumers are idempotent, so duplicates and redelivery
  converge, and they derive scope (such as the tenant) from the authoritative record.
- Work across components without a shared transaction may lag, but every failure must resolve by
  completion or removal. Coordinate it through an orchestrator with one completion contract, and
  record each completion as verified or attested.
- Configuration lives with the service that owns it; shared aggregation layers hold references only.

Pitfalls:
- Silent loss at the seams: hand-written field mappings that drop fields, caches that change types,
  per-process cursors that break across replicas, magic strings that reroute work.
- Second sources of truth that drift apart.

## Evolutionary change

- Migrate in steps that each leave the system working, with a way back: to replace a path, route
  traffic through a seam, grow the new path behind it, and retire the old one piece by piece.
- Feature flags: ship dark, release gradually, and remove the flag once the change has settled. Know
  what each flag gates and what it does not.
- Rollback paths: every step states how to undo it, including its data. Use expand and contract for
  schema and contract changes: add the new form, move readers and writers, then remove the old form.
- When correctness matters, run old and new side by side and compare their outputs before switching.
- Decommission in small changes that remove each dependant before its dependency, keeping every
  merge green, and remove configuration only after the code that reads it.
- Never remove a stateful resource from infrastructure code before protecting it, because removing
  the definition destroys the resource.

Pitfall: removal traps: stores destroyed when dropped from code, infrastructure that outlives its
definition, queued deploys that recreate it, configuration removed before the code that reads it.

## Decomposition

- Vertical slices: each ticket delivers a usable increment through every layer it needs, not one
  layer at a time.
  The first slice carries migration, rollback and observability.
- Independently shippable: each ticket can merge and deploy on its own without breaking anything;
  incomplete behavior hides behind a flag.
- Explicit acceptance criteria: observable conditions that tell anyone when the ticket is done.
- Dependency ordering: order by dependency first, then by risk, so the biggest unknowns are retired
  early. Mark what can run in parallel.
- No big-bang changes: if a step cannot ship and be reverted on its own, split it.
- One concern per ticket, sized so one person can finish it and have it reviewed within a cycle.
