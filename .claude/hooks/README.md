# Hooks

Shell scripts wired into Claude Code lifecycle events. Hooks are executed by the harness (not by Claude), which is why this is the right place for automated "every time X" behaviors.

## How to add a hook

1. Drop the script here, e.g. `pre-commit-format.sh`. Make it executable (`chmod +x`).
2. Wire it into the event in `../settings.json` under `hooks`:

   ```json
   "hooks": {
     "PostToolUse": [
       {
         "matcher": "Edit|Write",
         "hooks": [
           { "type": "command", "command": ".claude/hooks/pre-commit-format.sh" }
         ]
       }
     ]
   }
   ```

Events: `PreToolUse`, `PostToolUse`, `UserPromptSubmit`, `Stop`, `SubagentStop`, `Notification`, `SessionStart`, `SessionEnd`. See https://docs.claude.com/en/docs/claude-code/hooks for the full list and payload shape.

## Ideas worth building

- **`block-prod-tf-apply.sh`** (`PreToolUse`, `Bash` matcher) — refuse `terraform apply` when the cwd is a `prod` env dir without explicit user confirmation.
- **`reauth-nine.sh`** (`SessionStart`) — refresh `nine aws codeartifact token` so `uv sync` / `poetry install` don't fail mid-session.
- **`gitlab-archive-guard.sh`** (`PreToolUse`, `Edit|Write` matcher) — block edits inside `*-gitlab/` archive dirs (they're read-only history).
