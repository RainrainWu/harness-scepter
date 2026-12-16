# plan-issue sub-tickets

How to write each sub-ticket's description in the team's issue template. Read this before creating
or updating the sub-tickets.

## Layout

Write the description in the template's own layout (bold field names, one checked box under
Repository and under Type of Changes) and fill the fields, rather than applying the template as a
form, which would leave its answers empty. When the team has no issue template, use the same
layout without the Repository options it would list.

## Writing

- Under Repository and under Type of Changes, list every option the team's template lists and check
  exactly one box.
- Write the Prompts part for the agent that will implement it: requirements and constraints, never
  commands to run.
- Write each ticket so that it can be implemented without reading the others: include the context
  it needs, and link to the design spec for the rest.
- Point each dependency to the ticket it waits on, by link.
