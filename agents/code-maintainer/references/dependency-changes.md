# Dependency changes

- Justify every new dependency: what it replaces, why the standard library or an existing dependency
  is not enough, and how healthy its maintenance is.
- Pin versions the way the project does, update lock files through the dependency tooling rather
  than by hand, and confirm the resolved version actually changed.
- Check licenses, including those of new transitive dependencies.
- Move every place that pins the same version together: manifests, lock files, images and continuous
  integration configuration.
