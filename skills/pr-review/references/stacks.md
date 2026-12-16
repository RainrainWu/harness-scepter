# pr-review stacks

How to find a stack and review it as one, so findings that span pull requests are not split
across separate reviews. Read this first, before collecting anything.

## Finding the stack

- A pull request is in a stack when its base branch is the head branch of another open pull
  request, or its head branch is the base of another. Follow both directions until no open pull
  request is left, whichever one the link named.
- Order the stack from the bottom (based on the default branch) to the top. A single pull request is
  a stack of one.
- Pull requests from different authors can share a stack; each keeps its own author for its quality
  record.

## Collecting each pull request

- Collect every pull request on its own: its diff against its base, description, ticket, threads,
  checks on its head, and changed files. Never take one pull request's description or ticket as
  another's.
- Set each pull request's scope from its own description, ticket and diff: what it claims to change
  and which files and lines it touches. A change outside that scope is a finding on that pull
  request, as is a claimed change it does not make.

## Reviewing it as one

- Give the review task every pull request's own diff and scope, and the whole stack's diff against
  the default branch as context only, so changes that only make sense together, or a later pull
  request that undoes an earlier one, are visible.
- Attribute each finding to the pull request whose diff introduced the line; a finding that spans
  several goes on the lowest one it involves, and the others mention it in the draft.
- Anchor every comment to a line in its own pull request's diff and put it in that pull request's
  own pending review; never anchor one to the whole-stack diff, which no pull request shows.
- Set readiness per pull request (comments.md). A pull request above one that is sent back is
  "after its base": it gets its own comments, but no suggested action until the base is fixed,
  because the base's changes will move it.
- The suggested verdict, the pending review and the quality record are per pull request; the
  draft lists them in stack order.
