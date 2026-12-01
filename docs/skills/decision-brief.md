# decision-brief

Maintains the priority brief that engineering planning reads, by having secretary trace business needs, roadmap changes and their decision chains.

Source: [`skills/decision-brief/SKILL.md`](../../skills/decision-brief/SKILL.md). Conventions: [README](README.md).

```mermaid
flowchart TD
  classDef agent fill:#dbeafe,stroke:#1d4ed8,color:#1e3a8a
  classDef gate fill:#fee2e2,stroke:#b91c1c,color:#7f1d1d
  classDef output fill:#dcfce7,stroke:#15803d,color:#14532d
  classDef memory fill:#fef3c7,stroke:#b45309,color:#78350f
  start(["/decision-brief #lt;mode#gt;"]) --> mode{"Mode"}
  start -. "scope missing" .-> g0{{"Gate: say what is needed"}}:::gate
  mode -- refresh --> f0{"Current brief exists?"}
  f0 -- yes --> f1[["secretary: changes since the last refresh,<br/>causal and decision chains, conflicts kept"]]:::agent
  f0 -- "no (first run)" --> f1b[["secretary: current state of every initiative in scope"]]:::agent
  f1 --> f2
  f1b --> f2["Rank initiatives (prioritization-framework.md)"]
  f2 --> f3[/"Full brief, changes marked (priority-brief-template.md)"/]:::output
  f3 --> f4[("Caller memory: key points + refresh date")]:::memory
  mode -- "event #lt;change#gt;" --> e1[["secretary: trace the single change<br/>(causal-chains.md)"]]:::agent
  e1 --> e2[/"Change note (change-note-template.md)"/]:::output
  hc{{"Gate: sources conflict, or a change would stop work in progress →<br/>Decisions that need a human call"}}:::gate -.-> f3
  rs{{"Gate: unannounced plans or people matters → mark sections restricted"}}:::gate -.-> f3
```
