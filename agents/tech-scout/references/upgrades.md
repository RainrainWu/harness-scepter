# Upgrades

Type: Method

Read before analyzing or sizing a version change.

1. Read the notes for every version between the current one and the target, not only the latest:
   breaking changes, deprecations and their removal dates, security advisories fixed or introduced,
   end-of-support dates and any long-term-support line, and the minimums for plugins, extensions,
   transitive dependencies, runtime, platform and tooling.
2. Size a draft change on the working branch:
   - Move every pin together: base image, language version constraint, manifest, lock file and
     continuous integration configuration. Add minimum-version floors so the resolver cannot fall
     back silently.
   - Confirm the resolved version actually changed: the lock file, the installed version or the
     image. A pinned transitive dependency, a cached layer or an unchanged lock file can make an
     upgrade a silent no-op.
   - Build, then run the project's own tests, linters and type checks against the lock file.
   - Compare outputs before and after the upgrade, not only test results.
   - List what broke: the file, the error, the cause (a removed interface, changed behavior, a
     dependency conflict) and an estimate to fix it.
   - Note what the tests cannot see: changed defaults, connection and retry behavior, performance,
     and paths without tests.
3. Recommend a path: one step or stepwise through intermediate versions, the rollback plan, and what
   to watch after release.

Pitfall: partial upgrades: one pin moved while others stayed behind, or tests that resolve
dependencies outside the lock file.
