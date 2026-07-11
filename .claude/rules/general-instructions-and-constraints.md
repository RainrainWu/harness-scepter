# General Instructions and Constraints

Rules that apply across all 9fin repos and agents.

---

## 1. Cloud Resources and Deployments

Never directly execute commands that create, modify, or delete cloud resources or trigger deployments — including AWS CLI, Terraform applies, ECS/Lambda updates, S3 writes, SSM parameter changes, and GitHub Actions triggers.

Always generate the command or script and present it to the user. The user decides whether and when to run it.

---

## 2. Agent Markdown File Length

When creating or modifying agent `.md` files (under `.claude/agents/`), the body — everything after the YAML frontmatter (description + tools/permissions) — must not exceed 65 lines.

If a change would push the body past 65 lines, extract the excess into a separate file (e.g. `.claude/agents/references/<agent-name>-<topic>.md`) and link to it.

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

When a tool has no `-C`/`--dir` flag, split into two Bash calls with literal paths instead of a `cd` chain. If the workflow really needs a `cd`, wrap it in a script under `claude-workspace/.claude/scripts/` (or a skill's own `scripts/`) and invoke the script with literal args — the safety checks inspect the outer command, not what the script runs internally.

**Adding these commands to `permissions.allow` does NOT silence the prompts** — the hardcoded checks fire before the allowlist is consulted. The only reliable fix is to generate a different command shape.
