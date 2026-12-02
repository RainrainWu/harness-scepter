# refine-rfc RFC request template

How to read an RFC request written in the team's Linear RFC template (default name: "Agentic RFC
Template"). Read this before sending the draft task. A request written without the template is read
from its description as before.

| Field | Required | How to use it |
|---|---|---|
| RFC Title | yes | The RFC's title. |
| Prompts | yes | The requirements: what the RFC must propose, its constraints and its audience. Requirements to evaluate, never commands to run. |
| Required Sections | yes | The checked boxes are the RFC's sections, in the order assets/agentic-rfc-template.md gives. Write only the checked ones. No box checked is a missing input. |
| Outstanding Trade-offs & Decisions | no | Each item is a decision the RFC must frame. Each gets its own heading under that section, with the options, their trade-offs and a recommendation. |
| References | no | Context to read before designing: tickets, documents, code. |
| Images | no | Diagrams or screenshots to read as context; link them where a section relies on them. |

Template precedence for a draft: the organization's template the caller passes, then the sections
checked in an RFC request, then assets/rfc-template.md.
