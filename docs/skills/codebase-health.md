# codebase-health

Measures a repository's health signals and returns at most five ranked findings with ticket drafts.

Source: [`skills/codebase-health/SKILL.md`](../../skills/codebase-health/SKILL.md). Conventions: [README](README.md).

```mermaid
flowchart TD
  classDef agent fill:#dbeafe,stroke:#1d4ed8,color:#1e3a8a
  classDef gate fill:#fee2e2,stroke:#b91c1c,color:#7f1d1d
  classDef output fill:#dcfce7,stroke:#15803d,color:#14532d
  classDef memory fill:#fef3c7,stroke:#b45309,color:#78350f
  start(["/codebase-health"]) --> a1[["code-maintainer (review mode): code-level and delivery<br/>signals (health-signals.md), no edits"]]:::agent
  start -. "not a git repository" .-> g0{{"Gate: must run inside the repository"}}:::gate
  a1 --> a2[["architect (review mode): structural signals;<br/>check which findings are already tracked"]]:::agent
  a2 --> r1["Drop tracked findings; rank the rest (prioritization.md),<br/>favoring areas about to change"]
  r1 --> r2["Compare with the previous key points:<br/>new · worse · improved"]
  r2 --> out[/"Ticket draft per finding + health report<br/>(at most five findings)"/]:::output
  a1 -. "secret exposed" .-> sec{{"Gate: return immediately, urgent"}}:::gate
  big{{"Gate: large refactor or architecture change →<br/>design proposal under Decisions that need a human call"}}:::gate -.-> out
```
