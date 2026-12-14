# codebase-atlas mapping

What the topology holds and how to keep it stable from week to week. Read this before the architect
task, and pass it along.

## Areas

- An area is a part of the repository with one responsibility and a clear boundary: a service, a
  package, or a top-level module. Aim for five to fifteen areas; split one that mixes unrelated
  responsibilities, and merge ones that always change together.
- Give each area a stable id (lowercase letters and hyphens), a name, the paths it owns as globs,
  and its responsibility in one line. Every source path belongs to exactly one area; generated
  code, vendored code and lock files belong to none.
- Keep last week's ids. A renamed or split area lists its previous id, so the heatmap trend
  carries over.

## Edges

- An edge is a dependency from one area to another, or to a data store or external service, with
  its kind: import, call, event, shared data store or external service.
- Each edge carries its evidence, a file and line or a configuration entry. An edge read from
  names or documents rather than code is marked inferred.
- Data stores and external services are nodes too, named by what they are (the public product
  name, such as a database or a hosted service), never by an internal hostname or account.

## Boundary rules and drift

- List the boundary rules a checker enforces in continuous integration, and the ones only
  documented.
- Drift is any difference between the topology and the recorded architecture (architecture
  documents, decision records) or last week's topology: a new edge, a removed one, an edge that
  crosses a documented boundary, or a dependency cycle between areas.
