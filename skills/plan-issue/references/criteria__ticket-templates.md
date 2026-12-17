# plan-issue ticket templates

The fields of the team's Linear templates: what to read from the parent, and what goes in each
sub-ticket field. Read this before sending the design task, and again before creating or updating
the sub-tickets.

## Linear templates

The template names come from the caller. Default: the plan template is "Agentic Plan Template" and
the issue template is "Agentic Issue Template". Fetch the team's issue template with the tracker's
template tool before writing, because its repository options, required fields and label groups
differ between teams; never guess an option.

### The parent: plan template

| Field | Required | How to use it |
|---|---|---|
| Plan Title | yes | The parent's title; the goal the breakdown serves. |
| Prompt | yes | The requirements. Pass it to architect as the plan to design for. |
| References | no | Links architect reads for context before designing. |

A parent written without the template is read from its description as before.

### Each sub-ticket: issue template

| Field | Required | What to write |
|---|---|---|
| Title | yes | A verb plus the outcome. |
| Repository | yes | Exactly one option from the team's template. A repository missing from the options is a user gate: return it to the caller. |
| Type of Changes | yes | Exactly one of feature, fix, docs, style, refactor, test, build or others. |
| Prompts | yes | The instructions for the implementing agent, following assets/sub-ticket.schema.json. |
| References | no | The design spec section, the parent, and the documents the ticket needs. |
| Priority | on some teams | Set the issue's priority field; default Medium. |
| Label groups | no | Team-specific. Set one only when the breakdown clearly calls for it. |
| Assignee | yes | The owner, the account the issue tracker is signed in as, on every sub-ticket this skill creates. Leave an existing sub-ticket's assignee as it is. |
