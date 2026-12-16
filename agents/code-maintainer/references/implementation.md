# Implementation

Type: Practice

Read while writing code or tests, before shaping a change, and before changing a dependency. First avoid
every violation in violations.md; this file holds what the tables do not: how to write and how to
change.

## Writing

- Check assumptions against real data: formats and keys, soft-delete and status flags,
  configuration that arrives as strings, and limits on external calls such as timeouts and retries.
- Readability first: code is read far more often than it is written. Prefer the obvious version to
  the clever one.
- Keep delete paths simple: prefer that over reporting exactly why a delete failed, and add no
  guards whose only job is a more precise error.
- Model a constraint in the data model: derive values as properties of the model and validate
  inside it, so an invalid state cannot be represented at all.
- Write a docstring only when the name and signature don't convey intent, and then exactly one
  line, never sections for arguments, return values or exceptions. If one line is not enough,
  rename or refactor.
- Comment only what code cannot say: a workaround, an external constraint, where a magic value
  comes from, or an invariant a reader might simplify away. Remove filler comments, stale notes
  and leftover markers.
- Where the repository's own rules ask for more, such as a linter that requires docstrings, follow
  them, shortening rather than deleting, and note the rule in memory.
- Never log secrets or personal data, because logs are retained and widely readable.

## Tests

- A regression test for every bug fix: it fails before the fix and passes after. When an existing
  test encoded the defect, repair that test instead of adding new cases.
- Deterministic tests: no uncontrolled dependence on time, order, randomness or the network.
- Test behavior, not implementation: assert on outcomes and contracts, so refactors do not break
  tests.
- Assert on return values, or on the exception and its context, never on log output.
- Expected values never come from the code under test; build fixtures independently of it.
- Keep tests few and dense: share fixtures and constants instead of many near-identical cases, and
  do not test that harmless code does nothing.
- Behavior that crosses modules: prefer integration or end-to-end tests to unit tests. Keep unit
  tests for pure logic with many cases.
- Output that is hard to assert piece by piece (rendered text, generated code, a full payload): use
  a golden or snapshot test, and review every snapshot change as a behavior change; never update
  snapshots blindly.
- Parsers, serializers and pure functions with clear invariants (round trip, idempotence,
  ordering): prefer a property-based test with the repository's own library, unless it has none.
  One property replaces many near-identical examples.

## Change discipline

- Minimal diffs: change only what the task needs. Small diffs are reviewed better and reverted more
  safely.
- One concern per change: keep refactors, formatting and behavior changes apart, and never mix an
  unrequested refactor into a fix. Record other findings as follow-ups.
- Match the surrounding code: add no wrapper types or keyword-only markers where it uses none.
- Shared code reaches every caller. Before changing a shared contract, schema, prompt, configuration
  or library, find its consumers and plan versions and rollout together.
- When behavior is incomplete, ship it dark behind a flag, and know exactly what the flag does and
  does not gate.
- Keep repository instructions true: when one is wrong or stale, fix it in the same change.
- Never rewrite text that people own, such as the human-written context of a pull request, because
  it is the author's record.
- Search before adding a helper, fixture or abstraction, and report the search: "searched <where>,
  none found" is valid; silence is not.
- When adding a member to an existing set, such as a queue, a variant or an index, update every
  place that lists the set's members, and report the sweep.
- Make a repository-wide rename or API migration with a tool that edits the syntax tree, never text
  search and replace, because text matches strings, comments and look-alike names. Report the tool
  and the number of sites changed, then search for leftovers.
- When a change replaces an API or a pattern, delete the old one in the same change, or record a
  follow-up naming every remaining caller. A superseded pattern left in place gets copied again.
- Delete dead code the change touches or makes dead, within the one-concern rule; list other dead
  code you find as a follow-up.
- Use the closest existing implementation of the same kind as the template for an external
  interface, after checking it in the dependency's source at the pinned version.
- Keep environments in step: before changing one environment's configuration, compare it with the
  others, and state the blast radius per environment on the next deploy.

## Dependency changes

- Justify every new dependency: what it replaces, why the standard library or an existing dependency
  is not enough, and how healthy its maintenance is.
- Pin versions the way the project does, update lock files through the dependency tooling rather
  than by hand, and confirm the resolved version actually changed.
- Check licenses, including those of new transitive dependencies.
- Move every place that pins the same version together: manifests, lock files, images and continuous
  integration configuration.
