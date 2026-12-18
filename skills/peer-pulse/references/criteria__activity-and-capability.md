# peer-pulse activity and capability

What to count, which areas to list, what to measure on each capability axis, the bar each measure
must clear and how a score follows, so the caller learns what the person is strong at and how to
work with them. Read this before the secretary task, send it with that task, and read it again
before scoring.

## Activity numbers

| Source | Counts |
|---|---|
| Code host (GitHub) | Pull requests opened in any state, pull requests reviewed, repositories touched, median hours from opening to merge, lines added and deleted on merged pull requests |
| Issue tracker (Linear) | Issues completed, created and in progress; active projects; projects led; status updates posted |
| Documents (Notion) | Pages created, pages edited, databases touched |
| Chat (Slack), public channels only | Messages, threads started, thread replies, active channels |

- A count cut off by paging is a floor, written with a plus ("80+"); a count a tool cannot give is
  left empty, with the reason in the caveats.
- These counts measure activity, not impact, so they stay in their section, never in the summary
  or a score; scores rest only on the capability measures below.

## Most active areas

- At most five repositories, tickets, documents or channels with the most of the person's activity
  in the window, each with its activity in one phrase ("14 pull requests opened or reviewed") and
  the last date the person was active there.

## Capability measures

Collect each measure in the window, from work artifacts and public channels only. A measure whose
sample is below its minimum is "not assessable", never a miss.

| Axis | Measure | Met | Partly met | Minimum sample | Where it shows |
|---|---|---|---|---|---|
| Delivery | Peak weekly pull requests: the most opened in one ISO week | 4 or more | 2 or 3 | None | Pull requests the person opened |
| Delivery | First-round approvals: merged pull requests approved with no change request | 60% or more | 30% to 59% | 5 merged | Reviews on the person's merged pull requests |
| Delivery | Design proposals: standalone design documents or RFCs the person wrote | 1 or more that others commented on | 1 with no comments, or design reasoning only in pull requests or tickets | None | Documents, RFCs, pull request and ticket descriptions |
| Autonomy | Questions answerable from the code or documents | At most 1 in 4 | 2 in 4 | 4 questions | Questions the person asked in public channels and threads |
| Autonomy | Context in questions: the choice, what was tried, one specific ask | 3 in 4 or more | 2 in 4 | 4 questions | The same questions |
| Autonomy | Escalation: each blocker older than 2 working days raised with its owner or in the team's channel | All | Some | 1 blocker | Blocked tickets and the threads about them |
| Leadership | Requests ignored: requests to the person unanswered after 2 working days | None | 1 | 5 requests | Review requests, mentions, questions addressed to the person |
| Leadership | Consulted: people who sought the person's input | 3 or more | 1 or 2 | None | Review requests, mentions, decision documents |
| Leadership | Escalated requests: requests to the person that needed a reminder | None | 1 | 5 requests | The same requests |
| Collaboration | Pull request review time: mean hours from request to first review | 12 or fewer | 13 to 24 | 2 requests | Review requests to the person |
| Collaboration | Design review time: working days from request to first comment | 3 or fewer | 4 or 5 | 2 requests | Design documents and RFCs the person was asked to review |
| Collaboration | Public pings missed: mentions unanswered after 1 working day | None | 1 | 5 pings | Mentions in public channels |

- Give each measure its value with its base ("1 of 4"), its sample and up to two evidence links.
- Never count working hours, time of day, availability, leave or time planning as evidence,
  because they describe the person's life, not their work.

## Scores

Score each axis 1 to 3 from its assessable measures, against the bars above, never against other
people, because the score is for working with this person, not ranking them.

| Score | When |
|---|---|
| 3 | Every assessable measure met |
| 2 | Some met or partly met, at least one not fully met |
| 1 | No assessable measure met or partly met |
| Not assessed | No measure on the axis reaches its minimum sample |

- Give each score its reason in one line, naming the measures behind it.
- A score from one assessable measure is marked partial, because one measure is thin evidence.
