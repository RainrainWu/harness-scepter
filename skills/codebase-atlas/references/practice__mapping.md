# codebase-atlas mapping

What the topology holds. Read this before the architect task, and pass it along.

- Area: one responsibility behind a clear boundary (a service, package or top-level module); aim
  for five to fifteen. Give each a stable id (lowercase letters and hyphens), the globs it owns
  and a one-line responsibility; every source path belongs to exactly one area, and generated
  code, vendored code and lock files to none. Keep last week's ids; a renamed or split area lists
  its previous id so the trend carries over.
- Edge: a dependency on another area, a data store or an external service, with its kind and its
  evidence (a file and line, or a configuration entry). Mark an edge read from names or documents
  rather than code as inferred. Name data stores and external services by their public product,
  never by an internal hostname or account.
- Boundary rules: each one, and whether a checker enforces it in continuous integration.
- Drift: a new or removed edge, an edge across a documented boundary, or a dependency cycle,
  compared with the recorded architecture and last week's topology.
