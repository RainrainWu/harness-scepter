# tech-discovery relevance criteria

How to decide which discovered items go to tech-scout, and in what order. Read this before
filtering.

## Worth evaluating

Pass an item on when it fits the stack and meets at least one of the other two criteria. Judge each
criterion on evidence in the source, not on its claims alone.
- Fit with the stack: it applies to the languages, runtimes, platforms, data or workloads that the
  technology stack context describes, or it could replace something in that stack.
- A problem it solves for us: it addresses a gap, cost or risk that the technology stack context
  names.
- Maturity signals: a stable release or published results, active maintenance, use beyond its
  authors, and documentation.

## Skip

- Tools already in the technology stack, and their releases: note them for the caller instead. A
  paper or article describing a new technique for such a tool stays in.
- Hype without evidence: announcements, launch posts or claims with no results, code, benchmarks or
  users to check.
- Duplicates within the run: the same work reported by several sources. Keep the most primary
  source.

## Ranking

Rank the remaining items, highest first, and break ties with the next criterion:
1. Relevance: an item that solves a problem the technology stack context names comes before one
   that only fits the stack.
2. Evidence, by source tier: peer-reviewed papers, preprints, official documentation and
   changelogs, vendor blogs, then community discussion. Independent replication raises an item; a
   vendor benchmarking its own product lowers it.
3. Maturity: stable and maintained before experimental.
4. Cost of trying: the item that is cheaper to evaluate comes first.

When a list has more than 10 items, send batches of 10 in rank order, so the most relevant items
reach tech-scout first.
