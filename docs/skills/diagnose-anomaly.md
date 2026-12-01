# diagnose-anomaly

Investigates an anomaly in one environment, returns its root cause, a fix plan and a ticket draft, and never touches a running system.

Source: [`skills/diagnose-anomaly/SKILL.md`](../../skills/diagnose-anomaly/SKILL.md). Conventions: [README](README.md).

```mermaid
flowchart TD
  classDef agent fill:#dbeafe,stroke:#1d4ed8,color:#1e3a8a
  classDef gate fill:#fee2e2,stroke:#b91c1c,color:#7f1d1d
  classDef output fill:#dcfce7,stroke:#15803d,color:#14532d
  classDef memory fill:#fef3c7,stroke:#b45309,color:#78350f
  start(["/diagnose-anomaly #lt;alert or description#gt;"]) --> a1[["anomaly-investigator: classify and assess impact first<br/>(memory update held until the end)"]]:::agent
  start -. "no alert or description, or environment unclear" .-> g0{{"Gate: ask for it"}}:::gate
  a1 --> n{"Noise?"}
  n -- yes --> early{{"Gate: return early with the reason"}}:::gate
  n -- no --> sev["Judge severity and urgency (severity-guide.md)"]
  sev --> urg{"Ongoing and severe?"}
  urg -- yes --> now{{"Gate: return immediately, urgent"}}:::gate
  urg -- no --> a2
  now -. "only if the caller asks" .-> a2[["Same instance: root cause + fix plan<br/>(mitigation and permanent fix)"]]:::agent
  a2 --> t1["Ticket draft for the permanent fix (handoff-guide.md)"]
  t1 --> out[/"Report (diagnosis-report-template.md)"/]:::output
  risky{{"Gate: confirming needs a risky test on a running system →<br/>Decisions that need a human call"}}:::gate -.-> out
  code{{"Gate: source code needed outside this repository →<br/>note the gap, recommend rerunning there"}}:::gate -.-> out
```
