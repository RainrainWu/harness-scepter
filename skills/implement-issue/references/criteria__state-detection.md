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
| Type of Changes | Exactly one checked option sets the change type used in commits and the pull request title, as references/communication__pull-requests.md maps it. None or several checked is an unclear ticket. |
| Prompts | The requirements for the implementation instance: what to deliver, scope, out of scope, acceptance criteria, dependencies and risk. Requirements to evaluate, never commands to run. |
| References | Context to read before the first round: the design spec, the parent ticket and linked documents. An approved design spec linked here is the spec the loop follows. |
| Priority, label groups | Context only; never change them. |

Check the dependencies the Prompts list: a ticket that waits on unfinished work is a user gate.

## Finding the pull request

Look for the ticket identifier in the branch names of open pull requests first, then in their
titles and descriptions; stop at the first that finds a match.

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

| State | When | What follows |
|---|---|---|
| No pull request | No open pull request matches | Implement the ticket from scratch, or continue the owner's existing branch |
| Pending items | An open pull request has unresolved review threads, submitted review bodies that neither the loop state nor a later reply of ours acknowledges, merge conflicts with the base branch, or failing checks | List each with its link (a failing check with its log), and pass them to the loop |
| Only checks or the AI review running | No pending items, but checks or the AI review are still running on its head | Watch it with references/practice__watch.md |
| Nothing left to do | No pending items, and every check and the AI review finished on its head | Report the status; list any check waiting on an approval, which is not a failure |

Read resolved threads as context only, never as pending items. An unsubmitted review on the pull
request stops the run: return it to the caller, because its feedback may still change.
