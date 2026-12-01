# tool-watch

Follows the core tools: their news, the momentum of their alternatives, replacement feasibility, and upgrade sizing.

Source: [`skills/tool-watch/SKILL.md`](../../skills/tool-watch/SKILL.md). Conventions: [README](README.md).

```mermaid
flowchart TD
  classDef agent fill:#dbeafe,stroke:#1d4ed8,color:#1e3a8a
  classDef gate fill:#fee2e2,stroke:#b91c1c,color:#7f1d1d
  classDef output fill:#dcfce7,stroke:#15803d,color:#14532d
  classDef memory fill:#fef3c7,stroke:#b45309,color:#78350f
  start(["/tool-watch #lt;mode#gt;"]) --> mode{"Mode"}
  start -. "tools or versions missing" .-> g0{{"Gate: list what is missing"}}:::gate
  mode -- scan --> s1[["tech-scout: releases, deprecations, advisories,<br/>end of life, pricing and license per tool"]]:::agent
  s1 --> s2["Sort with classification.md:<br/>act now · plan · watch · ignore"]
  s2 --> s3{"Inside the repository?"}
  s3 -- yes --> s4["Check versions against lock files"]
  s3 -- no --> rep
  s4 --> rep
  mode -- trends --> t1[["tech-scout: momentum of confirmed alternatives,<br/>status changes, proposals where none confirmed"]]:::agent
  t1 --> t2{{"Gate: proposed alternatives → Alternatives to confirm"}}:::gate
  t2 --> rep
  mode -- "replace #lt;tool#gt; #lt;alternative#gt;" --> r1[["tech-scout: replacement assessment,<br/>trial plan if evidence is not first-hand"]]:::agent
  r1 --> rep
  mode -- "size #lt;tool#gt; #lt;version#gt;" --> z0{"Inside a git repository?"}
  z0 -- no --> zg{{"Gate: must run in the target repository"}}:::gate
  z0 -- yes --> z1[["tech-scout: draft upgrade on a working branch<br/>(size-procedure.md)"]]:::agent
  z1 --> rep
  rep[/"Report (report-template.md)"/]:::output
  hc{{"Gate: no safe upgrade path, hands-on trial needed,<br/>or irreversible / high-cost → Decisions that need a human call"}}:::gate -.-> rep
```
