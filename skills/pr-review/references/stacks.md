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

## Reviewing it as one

- Give the review task every pull request's own diff against its base, and the whole stack's diff
  against the default branch, so changes that only make sense together, or a later pull request
  that undoes an earlier one, are visible.
- Attribute each finding to the pull request whose diff introduced the line; a finding that spans
  several goes on the lowest one it involves, and the others mention it in the draft.
- Set readiness per pull request (comments.md). A pull request above one that is sent back is
  "after its base": it gets its own comments, but no suggested action until the base is fixed,
  because the base's changes will move it.
- The suggested verdict, the pending review and the quality record are per pull request; the
  draft lists them in stack order.
