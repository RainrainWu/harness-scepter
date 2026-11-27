# Boundaries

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
