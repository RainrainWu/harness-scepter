# Skills

Team-shared skills for the 9fin workspace. Each skill is a directory with a `SKILL.md` file.

```
skills/
└── <skill-name>/
    └── SKILL.md   # frontmatter (name, description, allowed-tools) + instructions
```

A skill is invoked via `/<skill-name>` once it lives here and Claude is running from `claude-workspace/`. See https://docs.claude.com/en/docs/claude-code/skills for the full spec.

## Ideas worth building

- **`/find-owner`** — given a feature/bug description, point at the most likely sub-repo (uses `../CLAUDE.md` routing index).
- **`/cross-repo-grep <pattern>`** — `rg` across all 28 sibling repos with sensible excludes (`node_modules`, `.venv`, `dist`).
- **`/deploy-staging <repo>`** — wraps the `make docker-build && make docker-push && make docker-release` dance for repos that follow that convention.
- **`/nine-auth`** — runs `nine aws codeartifact token` and the right `nine aws exec` invocation for the current account.
