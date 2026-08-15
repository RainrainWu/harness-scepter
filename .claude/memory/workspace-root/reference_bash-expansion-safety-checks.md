---
name: bash-expansion-safety-checks
description: "Bash shell-shape safety checks (cd-compound, $VAR, $(...), <(...)) ARE allowlistable via a bare `Contains <classifier>` rule in permissions.allow or a skill's allowed-tools — corrected 2026-08-14, an earlier version of this memory wrongly claimed they were not. Command-name rules like Bash(sort:*) are a separate mechanism."
metadata:
  node_type: memory
  type: reference
  originSessionId: 287e2279-025f-47c8-b78a-3317f87b85ec
  modified: 2026-08-14T21:55:00.000Z
---

Two **separate** permission mechanisms govern Bash calls. Diagnosing which one is prompting is the whole trick:

1. **Command-name rules** — `Bash(sort:*)`, `Bash(gh:*)`. A prompt here means the command simply isn't in `permissions.allow`. Fix: add it. Note a **piped command is checked as a whole**, so every segment needs a rule.
2. **Shell-shape classifiers** — matched by a bare `Contains <classifier>` string in `permissions.allow` (or in a skill's `allowed-tools`). This is the form Claude Code itself writes into `settings.local.json` when you pick "always allow" on the prompt.

**Correction (2026-08-14):** this memory and § 4 of the rules doc previously asserted these classifiers could NOT be allowlisted and that only changing the command shape would work. **That was wrong** — proven by finding these already present in `claude-workspace/.claude/settings.local.json`, written there by earlier interactive approvals. The claim was repeated to Rain three times before being checked. Lesson: verify a permissions claim against the actual settings files rather than against prior notes, especially when the user pushes back more than once.

Now allowed workspace-wide in `.claude/settings.json`, plus in the `implement-issue` and `pr-review` skills' `allowed-tools`:

```
Contains simple_expansion
Contains command_substitution
Contains subexpressions
Contains unquoted_variable_expansion
Contains expansion_obfuscation
Contains brace with quote character (expansion obfuscation)
```

Classifier reference:

| User-visible message | Trigger | Classifier |
|---|---|---|
| "Compound command contains cd with output redirection…" | `cd X && cmd > file` | `cd-compound-redirect` |
| "Compound command contains cd with write operation…" | `cd X && <mutating cmd>` | `cd-compound-write` |
| "changes directory before running git…" | `cd X && git …` | (cd + git) |
| "Command contains unquoted variable expansion" | `$VAR` outside quotes | `simple_expansion` |
| "Command contains subexpressions $()" | `$(...)` | `command_substitution` / `subexpressions` |
| "Contains process_substitution" | `<(...)` / `>(...)` | `process_substitution` |
| "Bare assignment to a non-allowlisted environment variable…" | `FOO=bar cmd` | (bare-assign) |

**Still prefer the clean shape.** The rules suppress the prompt, not the hazard — `cd X && …` genuinely can execute untrusted hooks from the target dir, and unquoted expansion genuinely misfires on paths with spaces. Preference order stays: (1) script wrappers under a skill's `scripts/` invoked with literal args (the outer command is variable-free and the script's internals are invisible to the checks); (2) literal-arg calls with placeholders substituted beforehand; (3) `git -C` / `make -C` over `cd X && …`. The allowlist exists so a legitimate one-off doesn't block a run.

Canonical rule: [`claude-workspace/.claude/rules/general-instructions-and-constraints.md § 4`](../../rules/general-instructions-and-constraints.md), which every sub-agent reads at invocation. Related: [[subagent-permissions]] — `permissions.allow` does **not** propagate to sub-agents, which is a genuinely different limitation and still true.
