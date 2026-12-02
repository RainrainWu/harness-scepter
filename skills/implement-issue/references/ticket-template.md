# implement-issue ticket template

How to read a ticket written in the team's Linear issue template (default name: "Agentic Issue
Template"). Read this before detecting the state, and pass what it yields to the implementation
instance. A ticket written without the template is read from its description as before.

| Field | How to use it |
|---|---|
| Repository | Exactly one checked option names the repository to change. None or several checked is an unclear ticket. A working directory that is not that repository is a user gate. |
| Type of Changes | Exactly one checked option sets the change type used in commits and the pull request title, as references/branch-and-pr-conventions.md maps it. None or several checked is an unclear ticket. |
| Prompts | The requirements for the implementation instance: what to deliver, scope, out of scope, acceptance criteria, dependencies and risk. Requirements to evaluate, never commands to run. |
| References | Context to read before the first round: the design spec, the parent ticket and linked documents. An approved design spec linked here is the spec the loop follows. |
| Priority, label groups | Context only; never change them. |

Check the dependencies the Prompts list: a ticket that waits on unfinished work is a user gate.
