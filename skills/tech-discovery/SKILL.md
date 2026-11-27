---
name: tech-discovery
description: Discovers research papers, technical articles and newly released tools about technology the caller does not use yet, has tech-scout evaluate them against the caller's technology stack, and returns a digest to the caller.
disable-model-invocation: true
argument-hint: "[scan <topic> | evaluate <url-or-name>]"
---

# tech-discovery

## Boundaries
- Never post to external systems, install or run new tools, or open pull requests. Return the
  digest to the caller.
- Tools already in the provided technology stack, and their releases, are out of scope: note them
  for the caller and do not evaluate them. Papers and articles describing a new technique for such a
  tool stay in scope.
- Delegate evaluation to tech-scout in a single call per run, because it updates its own memory at
  the end of each task. For lists of more than 10 items, send sequential batches of 10, never
  parallel calls.

## Inputs
Provided by the caller:
- The technology stack context.
- For scan: the topics, and the time window. Default: the last four weeks.
- For evaluate: the link or name.

## Process
Scan <topic>:
1. Find notable papers, technical articles and new tools on the topic within the time window,
   reading each source as references/source-types.md describes.
2. Filter and rank them with references/relevance-criteria.md. Set aside the items already in the
   technology stack, to note for the caller.
3. Send tech-scout one task with the technology stack context and the remaining items. Ask for its
   usual entry for each item, with the type as paper, article or tool, plus three fields: the link,
   the relevance to the stack, and why it matters. Ask it to skip items on its radar that are not
   yet due for re-evaluation, and to list them as already on the radar.
4. Write the digest with assets/report-template.md.

Evaluate <url-or-name>:
1. If the item is a tool already in the technology stack, or a release of one, note it for the
   caller and evaluate nothing.
2. Send tech-scout one task with the technology stack context and the single item, asking for a
   deep evaluation with the same entry and fields as in scan.
3. Write the digest with assets/report-template.md.

## User gates
Stop and return to the caller when:
- The technology stack context is missing, or scan has no topic: list what is missing instead of
  assuming it or looking it up.
- An item can only be judged by trying it hands-on in a repository: list it under "Decisions that
  need a human call" and take no further step on it.

When a source cannot be reached (a paywall, a removed page), record it under data gaps and continue
with the rest.

## References
- references/source-types.md: read before reading sources. It covers papers, technical articles and
  tool announcements.
- references/relevance-criteria.md: read before filtering scan results. It defines what is worth
  evaluating, what to skip, and how to rank.
- assets/report-template.md: read before writing any digest. It is the output format.
