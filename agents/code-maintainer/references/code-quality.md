# Code quality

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
