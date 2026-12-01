# plan-issue

Turns a parent ticket into a design spec and dependency-linked sub-tickets, stopping for approval before writing anything above the thresholds.

Source: [`skills/plan-issue/SKILL.md`](../../skills/plan-issue/SKILL.md). Conventions: [README](README.md).

```mermaid
flowchart TD
  classDef agent fill:#dbeafe,stroke:#1d4ed8,color:#1e3a8a
  classDef gate fill:#fee2e2,stroke:#b91c1c,color:#7f1d1d
  classDef output fill:#dcfce7,stroke:#15803d,color:#14532d
  classDef memory fill:#fef3c7,stroke:#b45309,color:#78350f
  start(["/plan-issue #lt;parent ticket#gt;"]) --> ex{"Parent already has sub-tickets?"}
  ex -- yes --> re["Reconcile: give them to architect to reuse"]
  re --> a1
  ex -- no --> a1[["architect (design mode): design spec, breakdown,<br/>size and risk per sub-ticket (breakdown-principles.md)"]]:::agent
  a1 --> gates{"Every gate passes?"}
  gates -- no --> g{{"Gates: blocking question · decision needs a human call ·<br/>over the thresholds or a system needing confirmation ·<br/>wrong repository → return to the caller"}}:::gate
  g -. "caller answers: same architect instance" .-> a1
  gates -- yes --> t1["Create or update sub-tickets (sub-ticket-template.md,<br/>ticket-writing.md) and set dependency links"]
  t1 --> t2["Attach the design spec to the parent"]
  t2 --> t3["Read back every write; record pass or fail"]
  t3 --> out[/"Plan report (plan-report-template.md)"/]:::output
```
