# retro

Lets a bot review its own recent work and return at most three evidence-backed improvement proposals for harness-scepter.

Source: [`skills/retro/SKILL.md`](../../skills/retro/SKILL.md). Conventions: [README](README.md).

```mermaid
flowchart TD
  classDef agent fill:#dbeafe,stroke:#1d4ed8,color:#1e3a8a
  classDef gate fill:#fee2e2,stroke:#b91c1c,color:#7f1d1d
  classDef output fill:#dcfce7,stroke:#15803d,color:#14532d
  classDef memory fill:#fef3c7,stroke:#b45309,color:#78350f
  start(["/retro [weekly | joint]"]) --> e1["Collect evidence (signals-and-evidence.md),<br/>owner notes marked retro:, last week's accepted proposals"]
  e1 --> few{"Enough activity for patterns?"}
  few -- no --> g1{{"Gate: report that; no proposals"}}:::gate
  few -- yes --> c1["Classify events: went well · friction · failure;<br/>keep patterns seen at least twice"]
  c1 --> c2["Attribute each pattern to a layer (layer-attribution.md)"]
  c2 --> c3["Check last week's changes had their effect;<br/>propose a revert if not"]
  c3 --> p1["Write proposals (proposal-template.md, proposal-rules.md),<br/>each with a retro-log entry"]
  p1 --> out[/"Retro report (retro-report-template.md)"/]:::output
  joint["Joint mode: group room with all bots; may also target<br/>_shared/collaboration.md and Peer sections"] -.-> e1
  gap{{"Gate: key source unavailable → report the gap,<br/>propose from what is available"}}:::gate -.-> p1
```
