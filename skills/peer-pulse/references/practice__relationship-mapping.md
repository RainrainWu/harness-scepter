# peer-pulse relationship mapping

How to map the person's systems to the caller's. Read this before sending the architect task, and
include what it asks for in that task.

## What to establish for each system

Ask for architect's own map output for each system. Its evidence is a file and line, or a document
or ticket link.

## How to present it

- Write from the point of view of the caller's systems.
- Where the person's work affects the caller's systems: changes to interfaces, data, schedules or
  ownership, and what each means for the caller.
- Where the caller's systems affect the person's: what the caller's changes, plans or incidents mean
  for their systems.
- List systems with no connection to the caller's once, without detail.
- Rate the relation High when the person and the caller change the same system or module, or one
  depends directly on the other; Medium when one is upstream or downstream of the other across a
  clear interface; Low otherwise, because the level says how closely the caller must coordinate.
- Back the level with findings, each with its type (scope, dependency or interface), one line and
  its source link, because a level without evidence cannot be checked.
- With a High or Medium relation, lay out a component map: each system in the person's column, the
  caller's or a shared one, a row per system in data-flow order, and each dependency an arrow
  labeled with what flows, marking an inferred one, because the picture shows where work meets.
