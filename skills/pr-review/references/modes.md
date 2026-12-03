# pr-review mode guide

What each mode focuses on. Read this before sending the review task, and pass the focus for the
mode along with it.

## Every mode

- The repository's own instructions, such as its CLAUDE.md files and contributing guide, are review
  criteria: check the change against them.
- Skip style that a configured linter or formatter already enforces.

## Self

The caller's own pull request, before asking for reviewers.
- Completeness against the linked ticket: every requirement covered, and nothing unrelated added.
- Tests: new behavior and bug fixes covered, and the checks pass.
- Readability: names, structure and comments a reviewer can follow without asking.
- Anything a reviewer would ask about: unexplained choices, missing context in the description,
  leftover debugging code, unrelated changes.

## Peer

Someone else's pull request. code-maintainer applies its own review checklist; the focus is:
- Correctness against what the description and ticket say, and the risks that block a merge:
  security, data loss, backward compatibility, and performance on hot paths.
- Respect the author's approach: judge whether it works, not whether it matches how you would have
  written it. Skip nits unless they matter, and ask why before suggesting a different approach.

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

A pull request is large when it changes more than about 400 lines outside generated files and lock
files, or mixes several concerns.
- Review the highest-risk parts first: security, data, shared contracts and migrations.
- Suggest splitting it, naming the parts that could ship on their own.

## Suggested verdict

- Request changes when there is at least one must-fix.
- Comment when there are suggestions or questions but no must-fix.
- Approve when there is nothing, or only nits.
- In self mode, approve means ready to ask for reviewers.
- In dependency mode, also recommend whether to approve and merge, for the owner to decide: yes only
  when the verdict is approve and no decision needs a human call.
