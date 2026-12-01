# refine-rfc

Drafts an RFC, revises one from review comments, or reviews someone else's design document, with architect doing the analysis and the design spec as the source of truth.

Source: [`skills/refine-rfc/SKILL.md`](../../skills/refine-rfc/SKILL.md). Conventions: [README](README.md).

```mermaid
flowchart TD
  classDef agent fill:#dbeafe,stroke:#1d4ed8,color:#1e3a8a
  classDef gate fill:#fee2e2,stroke:#b91c1c,color:#7f1d1d
  classDef output fill:#dcfce7,stroke:#15803d,color:#14532d
  classDef memory fill:#fef3c7,stroke:#b45309,color:#78350f
  start(["/refine-rfc #lt;mode#gt;"]) --> mode{"Mode"}
  start -. "inputs missing or document inaccessible" .-> g0{{"Gate: say what is needed"}}:::gate
  mode -- "draft #lt;requirements#gt;" --> d1[["architect (design mode): one analysis →<br/>design spec + RFC in the org template or rfc-template.md"]]:::agent
  d1 --> d2[/"RFC + design spec"/]:::output
  mode -- "revise #lt;rfc#gt;" --> v1["Collect every unresolved comment<br/>on the RFC and the spec"]
  v1 --> v2[["architect (revise mode): resolve each comment<br/>(comment-resolution.md), spec first, then the RFC"]]:::agent
  v2 --> v3[/"Revision with a reply draft per comment<br/>(revision-template.md)"/]:::output
  mode -- "review #lt;doc#gt;" --> r1[["architect (review mode)"]]:::agent
  r1 --> r2[/"Review (review-template.md)"/]:::output
  d1 -. "blocking open question" .-> q{{"Gate: return the questions"}}:::gate
  v2 -. "conflicting comments or product decisions" .-> c{{"Gate: Decisions that need a human call;<br/>revise everything else"}}:::gate
  r1 -. "code needed outside this repository" .-> w{{"Gate: note the gap, recommend rerunning there"}}:::gate
```
