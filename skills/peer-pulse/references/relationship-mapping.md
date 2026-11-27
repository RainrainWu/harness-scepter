# peer-pulse relationship mapping

How to map the person's systems to the caller's. Read this before sending the architect task, and
include what it asks for in that task.

## What to establish for each system

- Owner: the team or person that owns it, and the source that says so, such as an ownership file or
  a design document.
- Upstream dependencies: the systems, data and services it depends on.
- Downstream dependencies: the systems and consumers that depend on it.
- Interfaces and integration points: the interfaces, events, queues, shared data and schedules
  through which it connects to the caller's systems.
- Shared risks: failures, changes or deadlines on one side that would affect the other.

Give evidence for each: a file and line, or a document or ticket link. Mark every relationship that
was inferred rather than seen.

## How to present it

- Write from the point of view of the caller's systems.
- Where the person's work affects the caller's systems: changes to interfaces, data, schedules or
  ownership, and what each means for the caller.
- Where the caller's systems affect the person's: what the caller's changes, plans or incidents mean
  for their systems.
- List systems with no connection to the caller's once, without detail.
