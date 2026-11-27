# implement-issue state detection

How to find the ticket's pull request and classify its state. Read this first, before checking
anything out.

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
- A pull request with nothing left to do: no pending items. Checks that are still running do not
  count as pending; a later run picks up any failure. A check waiting on an approval is not a
  failure: list it for the report.

Read resolved threads as context only, never as pending items. An unsubmitted review on the pull
request stops the run: return it to the caller, because its feedback may still change.
