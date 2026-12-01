# wrap-up-cycle

Turns a cycle or a number of days into an update draft of what shipped, what is at risk, the decisions and what comes next, marking what changed since the previous update.

Source: [`skills/wrap-up-cycle/SKILL.md`](../../skills/wrap-up-cycle/SKILL.md). Conventions: [README](README.md).

```mermaid
flowchart TD
  classDef agent fill:#dbeafe,stroke:#1d4ed8,color:#1e3a8a
  classDef gate fill:#fee2e2,stroke:#b91c1c,color:#7f1d1d
  classDef output fill:#dcfce7,stroke:#15803d,color:#14532d
  classDef memory fill:#fef3c7,stroke:#b45309,color:#78350f
  start(["/wrap-up-cycle"]) --> a1[["secretary: status per item against the cycle commitment,<br/>carryover causes, activity in the window"]]:::agent
  start -. "scope or audience missing" .-> g0{{"Gate: list what is missing"}}:::gate
  a1 --> src{"Main source unreachable and draft misleading?"}
  src -- yes --> g1{{"Gate: report the gap, no partial update"}}:::gate
  src -- no --> inc["Decide what goes in (inclusion-criteria.md),<br/>keeping secretary's status labels"]
  inc --> cmp["Compare with the previous update or key points;<br/>mark what changed"]
  cmp --> out[/"Draft (weekly-update-template.md, audience-guide.md)"/]:::output
  out --> mem[("Caller memory: replace the key points")]:::memory
  sens{{"Gate: sensitive for the audience →<br/>mark needs review before posting"}}:::gate -.-> out
```
