# implement-issue

Takes a ticket to a qualified pull request by detecting its current state, then implementing it from scratch or addressing the feedback on its existing pull request, with code-maintainer implementing and reviewing in a loop until the change passes, and is always safe to rerun.

Source: [`skills/implement-issue/SKILL.md`](../../skills/implement-issue/SKILL.md). How to read and regenerate these diagrams: [README](README.md).

Usage: `/implement-issue <ticket-link-or-id> [max-rounds]`

![implement-issue flow](implement-issue/implement.svg)
