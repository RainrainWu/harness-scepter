# implement-issue

Implements a ticket or works a pull request's pending items through an implement-and-review loop, and opens or updates a draft pull request.

Source: [`skills/implement-issue/SKILL.md`](../../skills/implement-issue/SKILL.md). Conventions: [README](README.md).

```mermaid
flowchart TD
  classDef agent fill:#dbeafe,stroke:#1d4ed8,color:#1e3a8a
  classDef gate fill:#fee2e2,stroke:#b91c1c,color:#7f1d1d
  classDef output fill:#dcfce7,stroke:#15803d,color:#14532d
  classDef memory fill:#fef3c7,stroke:#b45309,color:#78350f
  start(["/implement-issue #lt;ticket#gt;"]) --> st["Detect the state (state-detection.md)"]
  start -. "wrong repository, branch not checkable,<br/>or someone else's branch without a PR" .-> g0{{"Gate: return to the caller"}}:::gate
  st --> s{"State"}
  s -- "nothing left" --> done[/"Report status; remove the worktree once merged"/]:::output
  s -- "unsubmitted review" --> ur{{"Gate: stop, feedback may still change"}}:::gate
  s -- "no PR, or pending items" --> wt["Check out the branch in the ticket's worktree;<br/>read the loop state file"]
  wt --> dec{"Approved design spec?"}
  dec -- no --> d1[["Implementation instance: name 1–3 decisions,<br/>rejected alternatives, precedent"]]:::agent
  d1 -. "no precedent and costly to reverse" .-> d2{{"Gate: return the options"}}:::gate
  d1 --> impl
  dec -- yes --> impl
  subgraph loop["Loop, at most N rounds (loop-rules.md)"]
    impl[["code-maintainer implementation instance:<br/>change + checks + commit, never push"]]:::agent
    impl --> rev[["New code-maintainer review instance:<br/>verdict + must-fix items"]]:::agent
    rev --> mf{"Must-fix items?"}
    mf -- yes --> impl
  end
  mf -- "none (pass)" --> pr["Open a draft PR (pr-body-template.md) or push;<br/>reply to and resolve addressed threads"]
  mf -. "still must-fix after N rounds" .-> nc{{"Gate: return the remaining must-fix items"}}:::gate
  pr --> rb["Read back every write"]
  rb --> mem[("code-maintainer memory: one update")]:::memory
  mem --> out[/"Run report (run-report-template.md)"/]:::output
  other{{"Gates: unclear ticket · infra change outside CI ·<br/>failing check out of scope or after 2 attempts ·<br/>comment needs discussion → return to the caller"}}:::gate
```
