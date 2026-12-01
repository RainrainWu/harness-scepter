# peer-pulse

Describes a person's recent work from work artifacts and public channels, with an optional map of how their systems relate to the caller's, and keeps a dated note.

Source: [`skills/peer-pulse/SKILL.md`](../../skills/peer-pulse/SKILL.md). Conventions: [README](README.md).

```mermaid
flowchart TD
  classDef agent fill:#dbeafe,stroke:#1d4ed8,color:#1e3a8a
  classDef gate fill:#fee2e2,stroke:#b91c1c,color:#7f1d1d
  classDef output fill:#dcfce7,stroke:#15803d,color:#14532d
  classDef memory fill:#fef3c7,stroke:#b45309,color:#78350f
  start(["/peer-pulse #lt;person#gt;"]) --> note[("Caller memory: read the note about the person,<br/>unless missing or expired")]:::memory
  note --> a1[["secretary: resolve identity across tools first,<br/>then the work in the window, with links"]]:::agent
  a1 --> id{"Exactly one person matches?"}
  id -- no --> g1{{"Gate: list the candidates"}}:::gate
  id -- yes --> sys{"Caller's own systems given?"}
  sys -- yes --> a2[["architect (map mode): relationship mapping<br/>(relationship-mapping.md)"]]:::agent
  sys -- no --> g2{{"Gate: skip the mapping, say what is missing"}}:::gate
  a2 --> fair
  g2 --> fair["Apply fair-description.md to everything returned"]
  fair --> out[/"Report, what changed since the last note (report-template.md)"/]:::output
  out --> save[("Caller memory: updated note, expiry rule (person-notes.md)")]:::memory
  save --> fu["Invite follow-up; update the note with new facts"]
  start -. "ratings, scores or personality judgments asked" .-> rate{{"Gate: return work facts instead, say why"}}:::gate
```
