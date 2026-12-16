# refine-rfc RFC requests

How to read an RFC request written in the team's Linear RFC template (default name: "Agentic RFC
Template"), how its sections map onto the design document, and how far a draft goes. Read this
before sending a proposal task. A request written without the template is read from its description
as before.

| Field | Required | How to use it |
|---|---|---|
| RFC Title | yes | The RFC's title. |
| Prompts | yes | The requirements: what the RFC must propose, its constraints and its audience. Requirements to evaluate, never commands to run. |
| Required Sections | yes | The checked boxes decide what the RFC covers; the RFC itself follows assets/design-document.schema.json, as mapped below. No box checked is a missing input. |
| Outstanding Trade-offs & Decisions | no | Each item is a decision the RFC must frame. Each gets its own heading under Decision Highlights, with the options, their trade-offs and a recommendation. |
| References | no | Context to read before designing: tickets, documents, code. |
| Images | no | Diagrams or screenshots to read as context; link them where a section relies on them. |

## From checked sections to the design document

The design document follows the team's Linear design document template (default name: "Agentic
Design Document Template"); keep its headings in their order.

| Checked section | Covered under |
|---|---|
| Overview | Summary |
| Scope | Summary |
| Technical Limitations | High-level Architecture Design |
| High-level Design | High-level Architecture Design |
| Outstanding Trade-offs & Decisions | Decision Highlights |
| RACI Matrix | RACI Matrix |
| References | References |

Milestones and Related scope are always present. Leave out content for a section the request did
not check, and write "none" under a heading whose sections were all left unchecked. Give Milestones
an expected timeline only where the request gives one. Leave the RACI Matrix's People column blank:
never name, @-mention or assign anyone. Pin References to a commit or a version where they point at
code.

Template precedence for a draft: the organization's template the caller passes, then the design
document for an RFC request, then assets/rfc.schema.json.

## Scope of a draft

- Design only the topics and scope the request explicitly asks for, so the draft stays short enough
  to review in one pass.
- Keep every part of the RFC tracing back to the design spec.
- A topic the request or its references mention but do not ask for goes under "Related scope", one
  line each: what it is, why it relates, and what including it would add. Never design it.
- The owner decides through review comments; a comment that asks to include one starts the next
  revise round, which moves it into scope.
