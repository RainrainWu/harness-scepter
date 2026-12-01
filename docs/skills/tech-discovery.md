# tech-discovery

Suggests recent papers for the owner to present, discovers items on a topic, or evaluates a single item, with tech-scout doing the evaluation.

Source: [`skills/tech-discovery/SKILL.md`](../../skills/tech-discovery/SKILL.md). Conventions: [README](README.md).

```mermaid
flowchart TD
  classDef agent fill:#dbeafe,stroke:#1d4ed8,color:#1e3a8a
  classDef gate fill:#fee2e2,stroke:#b91c1c,color:#7f1d1d
  classDef output fill:#dcfce7,stroke:#15803d,color:#14532d
  classDef memory fill:#fef3c7,stroke:#b45309,color:#78350f
  start(["/tech-discovery #lt;mode#gt;"]) --> mode{"Mode"}
  start -. "required input missing" .-> g0{{"Gate: list what is missing"}}:::gate
  mode -- "papers [focus]" --> p1[["tech-scout: ranked shortlist of 3–5 papers,<br/>each tied to a plan or system, with a pick"]]:::agent
  p1 --> p2{{"Gate: the owner chooses the paper"}}:::gate
  p2 --> dig
  mode -- "scan #lt;topic#gt;" --> s1["Find papers, articles and tools in the window<br/>(source-types.md)"]
  s1 --> s2["Filter and rank (relevance-criteria.md);<br/>set core tools aside for tool-watch"]
  s2 --> s3[["tech-scout: entry per item, in batches of 10"]]:::agent
  s3 --> dig
  mode -- "evaluate #lt;url-or-name#gt;" --> e0{"Core tool or its release?"}
  e0 -- yes --> note["Note it for the caller; evaluate nothing"]
  note --> dig
  e0 -- no --> e1[["tech-scout: deep evaluation;<br/>reading notes for a chosen paper"]]:::agent
  e1 --> dig
  dig[/"Digest (report-template.md)"/]:::output
  hc{{"Gate: only judgeable hands-on → Decisions that need a human call"}}:::gate -.-> dig
```
