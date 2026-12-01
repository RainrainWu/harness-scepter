# Skill flowcharts

One Mermaid flowchart per skill, for people reading the repository. Agents never read these files,
and skills never link to them. GitHub renders each chart.

Update a skill's chart in the same change as any edit to its process, inputs, user gates, delegated
agents or outputs, and add a chart for every new skill.

| Skill | What it does |
|---|---|
| [codebase-health](codebase-health.md) | Ranked health findings for a repository, with ticket drafts |
| [decision-brief](decision-brief.md) | Keeps the priority brief current from roadmap and business changes |
| [diagnose-anomaly](diagnose-anomaly.md) | Root cause and fix plan for an alert, without touching running systems |
| [implement-issue](implement-issue.md) | Implement-and-review loop that opens or updates a draft pull request |
| [peer-pulse](peer-pulse.md) | A fair, dated picture of a person's recent work |
| [plan-issue](plan-issue.md) | Design spec and dependency-linked sub-tickets for a parent ticket |
| [pr-review](pr-review.md) | Review draft for a pull request in self, peer or dependency mode |
| [refine-rfc](refine-rfc.md) | Drafts, revises or reviews an RFC or design document |
| [retro](retro.md) | A bot's weekly or joint retrospective, with up to three proposals |
| [tech-discovery](tech-discovery.md) | Paper suggestions, topic scans and single-item evaluations |
| [tool-watch](tool-watch.md) | News, alternative trends, replacement and upgrade sizing for core tools |
| [wrap-up-cycle](wrap-up-cycle.md) | Update draft for a cycle, marking what changed |

## Conventions

Start every chart with `flowchart TD` and these classes, so all charts read the same way:

```
  classDef agent fill:#dbeafe,stroke:#1d4ed8,color:#1e3a8a
  classDef gate fill:#fee2e2,stroke:#b91c1c,color:#7f1d1d
  classDef output fill:#dcfce7,stroke:#15803d,color:#14532d
  classDef memory fill:#fef3c7,stroke:#b45309,color:#78350f
```

| Element | Shape | Example |
|---|---|---|
| Invocation | stadium | `start(["/tool-watch #lt;mode#gt;"])` |
| Step the skill runs itself | rectangle | `s1["Sort with classification.md"]` |
| Decision or mode branch | diamond | `mode{"Mode"}` |
| Task sent to a sub-agent | subroutine, `:::agent` | `a1[["tech-scout: ..."]]:::agent` |
| User gate | hexagon, `:::gate` | `g1{{"Gate: ..."}}:::gate` |
| Output returned to the caller | parallelogram, `:::output` | `out[/"Report (report-template.md)"/]:::output` |
| Read or write of memory | cylinder, `:::memory` | `m1[("Caller memory: ...")]:::memory` |

- Quote every label. Write `<` and `>` as `#lt;` and `#gt;`, and break lines with `<br/>`.
- Draw a gate that stops the run as a dotted edge from the step that triggers it, labeled with the
  condition. Draw a gate that only adds a section to the output as a dotted edge into the output.
- Name the reference or asset file a step follows, so the chart points back to the skill's files.
