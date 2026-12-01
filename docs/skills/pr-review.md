# pr-review

Reviews a pull request in self, peer or dependency mode and returns a review draft, never acting on the pull request.

Source: [`skills/pr-review/SKILL.md`](../../skills/pr-review/SKILL.md). Conventions: [README](README.md).

```mermaid
flowchart TD
  classDef agent fill:#dbeafe,stroke:#1d4ed8,color:#1e3a8a
  classDef gate fill:#fee2e2,stroke:#b91c1c,color:#7f1d1d
  classDef output fill:#dcfce7,stroke:#15803d,color:#14532d
  classDef memory fill:#fef3c7,stroke:#b45309,color:#78350f
  start(["/pr-review #lt;link#gt; [mode]"]) --> m0{"Mode given?"}
  start -. "link missing or inaccessible" .-> g0{{"Gate: say what is needed"}}:::gate
  m0 -- no --> m1["Infer from the author:<br/>signed-in account → self · bot → dependency · else → peer"]
  m0 -- yes --> c1
  m1 --> c1["Collect diff, description, linked ticket, threads, CI;<br/>check out a temporary worktree"]
  c1 -. "cannot check out" .-> g1{{"Gate: review from the diff only, note it"}}:::gate
  c1 -. "secret in the diff" .-> sec{{"Gate: return immediately, urgent"}}:::gate
  c1 --> a1[["code-maintainer (review mode):<br/>focus for the mode from mode-guide.md"]]:::agent
  a1 --> dep{"Dependency mode?"}
  dep -- yes --> a2[["tech-scout: version analysis only, no draft"]]:::agent
  a2 --> a3[["Same code-maintainer: where the code uses<br/>the changed interfaces"]]:::agent
  a3 --> merge
  dep -- no --> merge["Merge findings, drop ones existing threads raise,<br/>label must-fix · suggestion · question · nit"]
  merge --> peer{"Peer mode?"}
  peer -- yes --> phr["Phrase each comment (comment-style.md)"]
  phr --> out
  peer -- no --> out
  out[/"Review draft (review-template.md)"/]:::output
  hc{{"Gate: breaking change, major version, affecting advisory,<br/>or design-direction concern → Decisions that need a human call"}}:::gate -.-> out
```
