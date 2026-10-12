# General Instructions and Constraints

Rules that apply across all 9fin repos and agents.

---

## 1. Cloud Resources and Deployments

Never directly execute commands that create, modify, or delete cloud resources or trigger deployments — including AWS CLI, Terraform applies, ECS/Lambda updates, S3 writes, SSM parameter changes, and GitHub Actions triggers.

Always generate the command or script and present it to the user. The user decides whether and when to run it.

---

## 2. Markdown File Length — Agents and Skills

The body — everything after the YAML frontmatter — must not exceed **65 lines** in:

- agent files under `.claude/agents/`
- skill files under `.claude/skills/`, both `SKILL.md` and everything in `references/`

Frontmatter does not count. A reference file with no frontmatter is measured whole.

If a change would push a body past 65 lines, extract the excess into a separate file
(`.claude/agents/references/<agent>-<topic>.md`, or a new `references/<topic>.md` in the skill)
and link to it.

**Compress, never amputate.** The limit is met by removing repetition across files,
over-explanation, worked examples that a sentence covers, meta-narration ("note that", "this is
important") and hedging — not by dropping a requirement, a literal path or command shape, a
threshold, or a gotcha with a silent failure mode. Where two files need the same rule, state it
once where it is enforced and cross-reference. If a file cannot reach 65 lines without losing a
requirement, say so and leave it over rather than cutting the requirement.

---

## 3. Progress Tracking for Non-Trivial Tasks

For any task with more than one file to edit, more than one command to run, or more than one thing to investigate, create a `progress.json` in the scratchpad directory before starting.

Each step requires:
- `id` — short slug
- `description` — what needs to be done
- `requirements` — specific, verifiable success conditions
- `evidence` — how completion is confirmed (command output, diff, test pass, etc.)
- `status` — `todo` | `wip` | `fail` | `done`

Constraints:
- Exactly one step may be `wip` at a time; steps run in strict order.
- Update `progress.json` and display the plan whenever a step starts, finishes, or fails.
- If context is running low, persist `progress.json` immediately — never sacrifice progress state to rush completion.

---

## 4. Bash Usage — Shell-Safety Hygiene

Claude Code has hard-coded shell-safety checks that fire even when the underlying command is on the allowlist. Each block interrupts Rain to click "approve." Do not generate any of these command shapes:

- **`cd <path> && …` with output redirection** trips `cd-compound-redirect`. Use `git -C <path> …`, `make -C <path> …`, or pass the absolute path to the tool directly (e.g. `grep -rn foo /abs/path`). If you truly need to capture output to a file, run the command without the redirect and rely on the tool-result or a follow-up `Read`.
- **`cd <path> && git …`** trips the "changes directory before running git — can execute untrusted hooks" warning. Always use `git -C <path> …`. The `cd` form is never required.
- **No inline `$VAR` / `$(…)`** in Bash calls. Substitute literal values before calling Bash — both trip separate expansion safety checks.
- **No process substitution `<(…)` / `>(…)`** — trips `process_substitution`. Write intermediate output to a file in the scratchpad and read it back in a second Bash call, or move the whole pipeline into a script under `scripts/` invoked with literal args.

When a tool has no `-C`/`--dir` flag, split into two Bash calls with literal paths instead of a `cd` chain. If the workflow really needs a `cd`, wrap it in a script under `claude-workspace/.claude/scripts/` (or a skill's own `scripts/`) and invoke the script with literal args — the safety checks inspect the outer command, not what the script runs internally.

**These checks CAN be allowlisted — corrected 2026-08-14.** An earlier version of this rule claimed they couldn't be; that was wrong. The classifiers are matched by a bare `Contains <classifier>` string in `permissions.allow` (or in a skill's `allowed-tools`), which is what Claude Code writes when you pick "always allow" on the prompt. The following are allowed workspace-wide in `.claude/settings.json`:

```
Contains simple_expansion
Contains command_substitution
Contains subexpressions
Contains unquoted_variable_expansion
Contains expansion_obfuscation
Contains brace with quote character (expansion obfuscation)
```

Note the *command-name* rules (`Bash(sort:*)` etc.) and these *classifier* rules are separate mechanisms — a missing `Bash(foo:*)` prompt is fixed by adding that command, a `Contains …` prompt by adding the classifier.

**Prefer the clean command shape anyway.** These rules suppress the prompt, not the underlying hazard: `cd X && …` really can run untrusted hooks from the target directory, and unquoted expansion really can misfire on paths with spaces. `git -C` / `make -C` / literal args / a `scripts/` wrapper remain the better habit — the allowlist is there so a legitimate one-off doesn't block the run, not as licence to stop caring about shape.

**A `cd` also drifts the session's working directory, and that costs more than a prompt.** An agent whose
frontmatter sets `memory: project` resolves "project" from the working directory, so spawning one while cwd
sits inside a subdirectory creates an orphaned `.claude/agent-memory/<agent>/` tree *there* — nothing reads
it, and it silently diverges from the versioned tree at `claude-workspace/.claude/agent-memory/`. Five such
trees had accumulated under `.claude/skills/` (observed 2026-09-10 — under `skills/`, `refine-rfc/`,
`inspect-doc/`, `ingestion-health/` and `pr-review/references/`; all empty, all removed). Each held exactly
the agents that skill spawns, which is the fingerprint of cwd drift. Keep the working directory at the repo
root and pass absolute paths.
