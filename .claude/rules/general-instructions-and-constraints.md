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
