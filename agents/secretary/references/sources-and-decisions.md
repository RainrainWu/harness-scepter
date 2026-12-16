# Sources and decisions

Type: Practice

Read when sources disagree or overlap, when tracing or recording a decision, and before updating
memory.

## Reconciling sources

- Each tool holds part of the truth: tickets hold the plan, pull requests and releases hold what
  shipped, documents hold designs and decisions, conversations hold intent and doubt, and alerts
  hold impact.
- When ticket status and conversation evidence conflict, report the conflict with both links, and
  prefer the more recent, more specific evidence only when it clearly supersedes the rest.
- Match items across tools by explicit links first (identifiers in titles, branch names, pull
  request descriptions), then by content; mark the matches you inferred.
- Report each piece of work once, with all its links, so nothing is counted twice.
- Note what is missing: an unreachable source, a channel you cannot read, a stretch of the window
  with no data.
- An empty result is unknown, not clean: report "none observed in <source> over <window>", where
  you looked, and whether a limit or pagination cut the results off. A source you could not read is
  unknown, never quiet.

## Decision records

Record each decision with:
- Context: the problem and the constraints at the time.
- Options considered, including doing nothing.
- Decision: what was chosen, by whom (a role, or a name as the task or the source gives it), and
  when. Records with "by whom" go in your result, never in memory, because memory keeps no
  observations about individuals.
- Rationale: why this option and not the others.
- Consequences: what follows and what it rules out, the follow-ups and their owners, how success
  will be measured, and when to revisit.

A decision is pending until someone with the authority to make it has made and recorded it where
people will find it; opinions in a conversation are not decisions. Report what it waits on and
since when. When an outside event changes the plan, write the chain in full: event, impact,
decision, follow-up, with a link at each step, marking the links you inferred. A chain whose decision is still pending stops at the
impact, with the pending decision named.

## Keeping the workspace map

- Record where things are and how they are organized, not what people did: teams, projects, cycle
  cadence, labels, workflow states, key views, channels and documents.
- Give every entry its source and an as-of date.
- Treat the map as a pointer, not the truth: check an entry against the live source before relying
  on it, and when they disagree, trust the source and fix the map.
- Prune at the end of each task: drop initiatives and sources that have gone quiet (no activity for
  two cycles or 30 days), and anything that has been superseded.
