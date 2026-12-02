# plan-issue Linear templates

How to read a parent ticket and write sub-tickets in the team's Linear issue templates. Read this
before sending the design task, and again before creating or updating the sub-tickets.

The template names come from the caller. Default: the plan template is "Agentic Plan Template" and
the issue template is "Agentic Issue Template". Fetch the team's issue template with the tracker's
template tool before writing, because its repository options, required fields and label groups
differ between teams; never guess an option.

## The parent: plan template

| Field | Required | How to use it |
|---|---|---|
| Plan Title | yes | The parent's title; the goal the breakdown serves. |
| Prompt | yes | The requirements. Pass it to architect as the plan to design for. |
| References | no | Links architect reads for context before designing. |

A parent written without the template is read from its description as before.

## Each sub-ticket: issue template

| Field | Required | What to write |
|---|---|---|
| Title | yes | A verb plus the outcome. |
| Repository | yes | Exactly one option from the team's template. A repository missing from the options is a user gate: return it to the caller. |
| Type of Changes | yes | Exactly one of feature, fix, docs, style, refactor, test, build or others. |
| Prompts | yes | The instructions for the implementing agent, following assets/sub-ticket-template.md. |
| References | no | The design spec section, the parent, and the documents the ticket needs. |
| Priority | on some teams | Set the issue's priority field; default Medium. |
| Label groups | no | Team-specific. Set one only when the breakdown clearly calls for it. |

Write the description in the template's own layout (bold field names, one checked box under
Repository and under Type of Changes) and fill the fields, rather than applying the template as a
form, which would leave its answers empty. When the team has no issue template, use the same
layout without the Repository options it would list.
