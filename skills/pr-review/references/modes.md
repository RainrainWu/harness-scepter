# pr-review modes

What each mode focuses on. Read this before sending the review task, and pass the focus for the
mode along with it.

## Every mode

- The repository's own instructions, such as its CLAUDE.md files and contributing guide, are review
  criteria: check the change against them.
- Skip style that a configured linter or formatter already enforces.
- Ask for every departure from what the repository already settled, each with its precedent; the
  label comes afterwards, from its impact (references/comments.md).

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

## Large pull requests

A pull request is large when it has more than 400 changed lines outside generated files and lock
files, or mixes several concerns.
- Suggest splitting it, naming the parts that could ship on their own.
