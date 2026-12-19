# pr-review modes

What each mode focuses on, and how to handle stacks. Read this first, before collecting anything,
and pass the focus for the mode along with the review task.

## Every mode

- The repository's own instructions, such as its CLAUDE.md files and contributing guide, are review
  criteria: check the change against them.
- Skip style that a configured linter or formatter already enforces.
- Ask for every departure from what the repository already settled, each with its precedent; the
  label comes afterwards, from its impact (references/criteria__comments.md).
- Review at the effort the atlas band of the riskiest module the change touches sets, because a
  light review misses what a heavy one would catch where a change is risky: Critical or High, max;
  Moderate, xhigh; Low, high. With no atlas for the repository, xhigh. Dependency mode is always
  high. Pass the touched modules' cards along: their labels, untested functions and hot spots say
  where to look first.

## Self

The caller's own pull request, before asking for reviewers.
- Whatever a reviewer would ask about, so reviewers can approve without a round trip: every ticket
  requirement covered and nothing unrelated, tests for new behavior and fixes with passing checks,
  readable names and structure, unexplained choices, missing context, leftover debugging code.
- The strictest standard, as for code the owner writes: a departure from what the repository already
  settled that cites its precedent is a concern, whatever its impact; one about a split convention
  stays a question.

## Peer

Someone else's pull request. code-maintainer applies its own violation tables; the focus is:
- Correctness against what the description and ticket say, and the risks that block a merge:
  security, data loss, backward compatibility, and performance on hot paths.
- Respect the author's approach: judge whether it works, not whether it matches how you would have
  written it. A departure from what the repository already settled is not their approach: report
  it, labeled by its impact. Skip nits unless they matter.

## Dependency

An automated version bump. tech-scout analyzes the versions; the focus for code-maintainer is:
- Where the code uses the interfaces that changed.
- Continuous integration results, and whether the checks that ran exercise the changed code.

## Infrastructure changes

In any mode, when the change touches infrastructure code or workflow definitions:
- Every module source and action reference is pinned to a reference that exists.
- Every input passed is one the source accepts at that pinned reference.
- A change to one environment comes with the same change to its counterparts, or says why not.
  Read the repository's environment layout from memory.

## Stacks

In any mode, find the stack first and review it as one, so findings that span pull requests are
not split across separate reviews.

### Finding the stack

- A pull request is in a stack when its base branch is the head branch of another open pull
  request, or its head branch is the base of another. Follow both directions until no open pull
  request is left, whichever one the link named.
- Order the stack from the bottom (based on the default branch) to the top. A single pull request is
  a stack of one.
- Pull requests from different authors can share a stack; each keeps its own author for its quality
  record.

### Collecting each pull request

- Collect every pull request on its own: its diff against its base, description, ticket, threads,
  checks on its head, and changed files. Never take one pull request's description or ticket as
  another's.
- Set each pull request's scope from its own description, ticket and diff: what it claims to change
  and which files and lines it touches. A change outside that scope is a finding on that pull
  request, as is a claimed change it does not make.

### Reviewing it as one

- Give the review task every pull request's own diff and scope, and the whole stack's diff against
  the default branch as context only, so changes that only make sense together, or a later pull
  request that undoes an earlier one, are visible.
- Give it each pull request's checks, and ask it to attribute each finding and to return each
  pull request's readiness; a finding that spans several goes on the lowest one it involves, and
  the others mention it in the draft.
- Anchor every comment to a line in its own pull request's diff and put it in that pull request's
  own pending review; never anchor one to the whole-stack diff, which no pull request shows.
- Keep each pull request's readiness as code-maintainer returns it
  (references/criteria__comments.md). One above a sent-back pull request is "after its base": it
  gets its own comments, but no suggested action until the base is fixed.
- The suggested verdict, the pending review and the quality record are per pull request; the
  draft lists them in stack order.

## Large pull requests

A pull request is large when it has more than 400 changed lines outside generated files and lock
files, or mixes several concerns.
- Suggest splitting it, naming the parts that could ship on their own.
