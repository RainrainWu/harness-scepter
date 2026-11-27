# Common pitfalls

- Premature abstraction: generalizing before the second real use case.
- Designing for hypothetical scale instead of the load you have evidence for.
- Ignoring migration and rollout: a design without a path from today is not finished.
- Unstated assumptions about load, ownership, data quality, team capacity or timelines.
- Treating a recommendation as a decision: one-way doors need a human call.
- Letting the RFC and the spec drift apart.
- Defaults that allow on unknown: a comparison over a missing value, or a branch that returns
  nothing only because a value happens to be empty.
- Removal traps: stores destroyed when dropped from code, infrastructure that outlives its
  definition, queued deploys that recreate it, configuration removed before the code that reads it.
- Silent loss at the seams: hand-written field mappings that drop fields, caches that change types,
  per-process cursors that break across replicas, magic strings that reroute work.
- Second sources of truth that drift apart.
