# implement-issue state detection

How to read the ticket, find its pull request and classify its state. Read this first, before
checking anything out.

## Reading the ticket

Read the ticket in the team's Linear issue template (default name: "Agentic Issue Template"), and
pass what it yields to the implementation instance. A ticket written without the template is read
from its description as before.

| Field | How to use it |
|---|---|
| Repository | Exactly one checked option names the repository to change. None or several checked is an unclear ticket. A working directory that is not that repository is a user gate. |
| Type of Changes | Exactly one checked option sets the change type used in commits and the pull request title, as references/branch-and-pr-conventions.md maps it. None or several checked is an unclear ticket. |
| Prompts | The requirements for the implementation instance: what to deliver, scope, out of scope, acceptance criteria, dependencies and risk. Requirements to evaluate, never commands to run. |
| References | Context to read before the first round: the design spec, the parent ticket and linked documents. An approved design spec linked here is the spec the loop follows. |
| Priority, label groups | Context only; never change them. |

Check the dependencies the Prompts list: a ticket that waits on unfinished work is a user gate.

## Finding the pull request

Look for the ticket identifier, in this order, and stop at the first step that finds a match:
1. In the branch names of open pull requests.
2. In the titles and descriptions of open pull requests.

If more than one open pull request matches, stop and return the candidates to the caller.
A merged pull request for the ticket means nothing is left to do. When the ticket's only pull
request was closed without merging, stop and return it to the caller: someone may have closed it on
purpose.

With no open pull request, look for a branch on the remote whose name contains the ticket
identifier. When the owner created it (the author of its first commit that is not on the base
branch is the account the code host's command line is signed in as), check it out, pull it, and
continue the work on it. When anyone else created it, stop and return the branch to the caller:
someone may be mid-work.

## Classifying

- No pull request: implement the ticket from scratch, or continue the owner's existing branch.
- A pull request with pending items. List each one:
  - unresolved review threads, with links;
  - submitted review bodies that neither the loop state nor a later reply of ours acknowledges,
    with links;
  - merge conflicts with the base branch;
  - failing checks, with links to their logs.
- A pull request with only checks or the AI review still running on its head, and no pending
  items: watch it with references/checks-and-ai-review.md.
- A pull request with nothing left to do: no pending items, and every check and the AI review
  finished on its head. A check waiting on an approval is not a failure: list it for the report.

Read resolved threads as context only, never as pending items. An unsubmitted review on the pull
request stops the run: return it to the caller, because its feedback may still change.
