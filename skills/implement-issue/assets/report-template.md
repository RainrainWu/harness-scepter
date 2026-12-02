# implement-issue run report template

Fill every section in this order. Write "none" when a section has nothing to report.
When a user gate stopped the run, put "Stopped: <the gate>" on the first line, followed by what is
needed to continue.

## State and outcome
- State detected: <no pull request, pending items, or nothing left to do>
- What was done: <one or two lines>

## Rounds
- Rounds run: <number> of <maximum>
- Round <number>: <must-fix items>
- Final check results: <the combined check that continuous integration runs: passed or failed>

## Pull request
<link>

## Checks
- <check name>: <failing, fixed or waiting on an approval>; <in scope or out of scope>; <run link>

## Replies
- Posted: <comment link>: <the reply, and the commit it points to>; <thread resolved or left open>
- Threads left open: <thread link>: <what remains>
- Review bodies acknowledged: <review link>
- Drafts waiting for a decision: <comment link>: <the draft reply>

## Writes read back
- <the write>: <pass or fail, and what differed>

## Decisions made
- <decision: the alternatives rejected, and the precedent it copies>

## Decisions that need a human call
- <the decision, the options, and what it waits on>

## Remaining risks
- <risk>

## Memory
<Whether code-maintainer's memory was updated, and with what.>
