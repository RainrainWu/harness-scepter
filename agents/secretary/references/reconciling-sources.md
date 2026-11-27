# Reconciling sources

- Each tool holds part of the truth: tickets hold the plan, pull requests and releases hold what
  shipped, documents hold designs and decisions, conversations hold intent and doubt, and alerts
  hold impact.
- When ticket status and conversation evidence conflict, prefer the more recent and more specific
  evidence, and report the conflict with both links.
- Match items across tools by explicit links first (identifiers in titles, branch names, pull
  request descriptions), then by content; mark the matches you inferred.
- Report each piece of work once, with all its links, so nothing is counted twice.
- Note what is missing: an unreachable source, a channel you cannot read, a stretch of the window
  with no data.
- An empty result is unknown, not clean: report "none observed in <source> over <window>", where
  you looked, and whether a limit or pagination cut the results off. A source you could not read is
  unknown, never quiet.
