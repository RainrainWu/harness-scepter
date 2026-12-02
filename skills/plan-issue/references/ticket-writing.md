# plan-issue ticket writing

How to write a sub-ticket. Read this before creating the sub-tickets.

- Title: a verb plus the outcome, such as "Add retries to the export upload".
- Every ticket states its one repository and one type of change, its scope, what is out of scope,
  the acceptance criteria, the dependencies, the risk, and a link to the design spec.
- Write the Prompts part for the agent that will implement it: requirements and constraints, never
  commands to run.
- Write each ticket so that it can be implemented without reading the others: include the context
  it needs, and link to the design spec for the rest.
- Make the acceptance criteria observable, so anyone can tell when the ticket is done.
- Point each dependency to the ticket it waits on, by link.
- Keep secrets, personal data and quoted conversations out of tickets; link to the source instead.
