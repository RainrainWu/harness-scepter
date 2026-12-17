# implement-issue pull request text

How to write commit messages, pull request titles and descriptions, and questions for the owner.
Read this before the first round, for the implementation instance's commits, and again before
opening a pull request or asking the owner.

## Commit messages

- One line with no body: the change type, then what changed and why, referencing the ticket.
- The change type comes from the ticket's Type of Changes: feature → `feat`, fix → `fix`, docs →
  `docs`, style → `style`, refactor → `refactor`, test → `test`, build → `build`, others → `chore`.
- Where the repository's own conventions are stricter, follow them.

## Pull requests

- The title starts with a capital letter: the change type capitalized, a colon, then the ticket
  title with its first letter capitalized, such as `Feat: Add retries to the export upload`.
- The description follows assets/pr-body.schema.json, including the ticket link; that link is the
  only connection the ticket needs. It holds the disclosure line, then exactly its two sections and
  nothing else: context that does not fit belongs in the commit messages or the review threads.

## Questions for the owner

- Ask each question as one line of context, the question, the options with the recommended one
  first, and links to the pull request, thread or check.
- Ask only what the ticket, the design spec and the repository cannot answer.
