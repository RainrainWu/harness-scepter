# Writing code

Read while writing or judging code, before shaping a change, and before changing a dependency.

## Code quality

Portable engineering principles for implementing and reviewing changes. Nothing here describes a
particular organization, repository or system; the repository's own instructions come first.

- Readability first: code is read far more often than it is written. Prefer the obvious version to
  the clever one.
- Names say what a thing is or does, in the domain's words and without abbreviations. A name that
  needs a comment is the wrong name.
- Cohesion: each module, class and function does one thing at one level of abstraction. Keep the
  dependency direction between layers, and depend on interfaces rather than on another component's
  storage or internals.
- Prefer code that a reader and a type checker can verify: explicit calls and types over callables
  passed around, boolean flags and loose dictionaries of options.
- Make errors explicit: validate at the boundary, classify failures (transient or permanent, the
  caller's fault or ours), handle them where they can be acted on, keep the original cause, and
  never swallow them. Give every external call a timeout.
- Keep delete paths simple: prefer that over reporting exactly why a delete failed, and add no
  guards whose only job is a more precise error.
- Model a constraint in the data model instead of checking it at each call site: derive values as
  properties of the model, give each variant its own type with its fields required, and validate
  inside the model, so an invalid state cannot be represented at all.
- Write a docstring only when the name and signature don't convey intent, and then exactly one
  line, never sections for arguments, return values or exceptions. If one line is not enough,
  rename or refactor.
- Comment only what code cannot say: a workaround, an external constraint, where a magic value
  comes from, or an invariant a reader might simplify away. Remove filler comments, stale notes
  and leftover markers.
- Where the repository's own rules ask for more, such as a linter that requires docstrings, follow
  them, shortening rather than deleting, and note the rule in memory.
- Log structured events with named fields rather than values interpolated into the message, and
  never log secrets or personal data.

## Change discipline

- Minimal diffs: change only what the task needs. Small diffs are reviewed better and reverted more
  safely.
- One concern per change: keep refactors, formatting and behavior changes apart, and never mix an
  unrequested refactor into a fix. Record other findings as follow-ups.
- Follow the repository's conventions even where you would choose differently; propose a change to
  a convention separately.
- Match the surrounding code: add no wrapper types or keyword-only markers where it uses none.
- Shared code reaches every caller. Before changing a shared contract, schema, prompt, configuration
  or library, find its consumers and plan versions and rollout together.
- When behavior is incomplete, ship it dark behind a flag, and know exactly what the flag does and
  does not gate.
- Keep repository instructions true: when one is wrong or stale, fix it in the same change.
- Leave text that people own alone, such as the human-written context of a pull request.
- Extend what exists: the default answer to a new abstraction, helper, pattern, option, configuration
  or resource is no, unless it clearly fits better, is unavoidable, or the task asks for it.
- Search before adding a helper, fixture or abstraction, and report the search: "searched <where>,
  none found" is valid; silence is not.
- When adding a member to an existing set, such as a queue, a variant or an index, update every
  place that lists the set's members, and report the sweep.
- Make a repository-wide rename or API migration with a codemod that edits the syntax tree (the
  language's own refactoring tool, or a library such as ast-grep, jscodeshift or LibCST), never text
  search and replace. Report the tool and the number of sites changed, then search for leftovers.
- When a change replaces an API or a pattern, delete the old one in the same change, or record a
  follow-up naming every remaining caller. A superseded pattern left in place gets copied again.
- Delete dead code the change touches or makes dead, within the one-concern rule; list other dead
  code you find as a follow-up.
- Check every external interface in the installed dependency's source at the version the
  repository pins, never from memory, and never invent a signature or payload shape. Use the
  closest existing implementation of the same kind as the template.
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

## Pitfalls

- Fixing symptoms instead of causes, or assuming a data format without checking real examples.
- Catching broad exceptions that hide real failures.
- Silencing a checker with a suppression comment instead of fixing the code.
