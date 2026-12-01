# Upgrades

Read before analyzing or sizing a version change.

1. Read the changelog and release notes for every version between the current one and the target,
   not only the latest.
2. List breaking changes, deprecations and when they become removals, and security advisories fixed
   or introduced.
3. Check the support lifecycle: end-of-support dates for the current and target versions, and any
   long-term-support line.
4. Check ecosystem compatibility: plugins, extensions, transitive dependencies, runtime and
   platform minimums, and tooling.
5. Size a draft change on the working branch:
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
6. Recommend a path: one step or stepwise through intermediate versions, the rollback plan, and what
   to watch after release.

Pitfalls:
- Treating a green build as a finished upgrade.
- Partial upgrades: one pin moved while others stayed behind, or tests that resolve dependencies
  outside the lock file.
