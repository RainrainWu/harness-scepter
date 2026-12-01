# pr-review

Reviews a pull request in self, peer or dependency mode, has code-maintainer review the diff and, for a version bump, tech-scout analyze the version change, and returns a review draft to the caller without ever acting on the pull request.

Source: [`skills/pr-review/SKILL.md`](../../skills/pr-review/SKILL.md). How to read and regenerate these diagrams: [README](README.md).

Usage: `/pr-review <pr-link> [self | peer | dependency]`

![pr-review flow](pr-review/review.svg)
