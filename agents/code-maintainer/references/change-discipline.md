# Change discipline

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
- Extend what exists: the default answer to a new abstraction, helper, pattern or resource is no,
  unless it clearly fits better, is unavoidable, or the task asks for it.
- Search before adding a helper, fixture or abstraction, and report the search: "searched <where>,
  none found" is valid; silence is not.
- When adding a member to an existing set, such as a queue, a variant or an index, update every
  place that lists the set's members, and report the sweep.
- Check every external interface in the installed dependency's source at the version the
  repository pins, never from memory, and never invent a signature or payload shape. Use the
  closest existing implementation of the same kind as the template.
- Keep environments in step: before changing one environment's configuration, compare it with the
  others, and state the blast radius per environment on the next deploy.
