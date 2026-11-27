# implement-issue loop state template

The format of the loop state file. Update it after every step, so that the run can resume after
context compaction or a rerun.

- Ticket: <link>
- Branch: <name>
- State detected: <no pull request, pending items, or nothing left to do>
- Current round: <number> of <maximum>

## Round history

### Round <number>
- Must-fix items: <list>
- Check results: <format, lint, type check and tests: passed or failed>
- Review verdict: <pass or changes required>

## Check attempts
Counted across runs.
- <check name>: <attempts>; <in scope or out of scope>

## Acknowledged review bodies
- <review link>: <round, and the comment that acknowledged it>

## Decisions made
- <decision, the alternatives rejected and why, and the precedent it copies>

## Open questions
- <question, and who can answer it>
