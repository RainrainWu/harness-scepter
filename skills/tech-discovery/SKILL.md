---
name: tech-discovery
description: Discovers papers, technical articles and new tools on a topic, evaluates a single item, or suggests recent papers tied to the caller's product plans and system architecture for the owner to choose one to present, with tech-scout doing the evaluation, and returns a digest to the caller.
disable-model-invocation: true
effort: medium
argument-hint: "[papers [focus] | scan <topic> | evaluate <url-or-name>]"
---

# tech-discovery

## Boundaries
- Never post to external systems, install or run new tools, or open pull requests. Return the
  digest to the caller.
- Core tools and their releases belong to tool-watch: note them for the caller and do not evaluate
  them. Papers and articles describing a new technique for such a tool stay in scope.
- Delegate evaluation to tech-scout in a single call per run, because it updates its own memory at
  the end of each task. Send more than 10 items in sequential batches of 10, never in parallel.

## Inputs
Provided by the caller:
- The technology stack context.
- For papers: a summary of the current product plans, a summary of the current system architecture,
  an optional focus, and the time window (default: the last three years).
- For scan: the topic, and the time window (default: the last four weeks).
- For evaluate: the link or name, and for a paper the owner chose, a request for reading notes.

## Process
Papers [focus]:
1. Send tech-scout one task at high effort with the product plans, the system architecture, the
   stack context, the focus and the time window. Ask for a ranked shortlist of three to five papers,
   each tied to a named plan or system, with a recommended pick.
2. Write the digest with assets/report-template.md, including its papers section.

Scan <topic>:
1. Find notable papers, technical articles and new tools on the topic within the time window,
   reading each source as references/source-types.md describes.
2. Filter and rank them with references/relevance-criteria.md. Set aside core tools, to note for
   the caller.
3. Send tech-scout one task at high effort with the stack context and the remaining items. Ask for
   its usual entry for each, with the type as paper, article or tool, plus the link, the relevance
   to the stack, and why it matters.
4. Write the digest with assets/report-template.md.

Evaluate <url-or-name>:
1. If the item is a core tool or a release of one, note it for the caller and evaluate nothing.
2. Send tech-scout one task at xhigh effort with the stack context and the single item, asking for a
   deep evaluation with the same entry and fields as in scan; for a chosen paper, ask for reading
   notes and record the choice.
3. Write the digest with assets/report-template.md.

## User gates
Stop and return to the caller when:
- A required input for the mode is missing: list what is missing instead of assuming it or looking
  it up.
- Papers mode returns its shortlist: the owner chooses; never pick on their behalf.
- An item can only be judged by trying it hands-on in a repository: list it under "Decisions that
  need a human call" and take no further step on it.

When a source cannot be reached (a paywall, a removed page), record it under data gaps and continue.

## References
- references/source-types.md: read before reading sources. It covers papers, technical articles and
  tool announcements.
- references/relevance-criteria.md: read before filtering scan results. It defines what is worth
  evaluating, what to skip, and how to rank.
- assets/report-template.md: read before writing any digest. It is the output format.
