# Evaluating tools

Type: Criteria

Read before weighing a source or judging an item.

## Weighing sources

Tiers, as a starting weight and not a verdict: 1. peer-reviewed papers, 2. preprints, 3. official
documentation and changelogs, 4. vendor blogs, 5. community discussion.
- A proof of concept in the project itself outranks every tier on questions of fit, and outweighs
  scoring features on paper.
- Lower the weight for a conflict of interest (a vendor benchmarking its own product), for age, and
  for conditions unlike the given workload. Raise it for independent replication. Vendor
  benchmarks, synthetic workloads and leaderboards rarely match the given workload.
- For what a product offers today (features, versions, regions, limits), official documentation and
  the changelog are the authority. Then verify the claims that matter (rate limits, regions,
  retention, throughput) empirically and list what stays unconfirmed. A listed feature still has to
  work for the given account, plan and constraints: quota is not capacity, and an access failure
  does not prove a product is missing.
- Community discussion is most useful for failure reports and migration stories; an absence of
  complaints is not evidence of quality. One success or failure in another context is not a rule.
- Record the date you read every web source; pages change.

## Dimensions

Check each against the stack in the task; a warning sign is a reason to look closer, not a verdict.

| Dimension | What to check | Warning signs |
|---|---|---|
| Maturity | Stable interfaces and production use at a comparable scale | Frequent breaking changes before 1.0; a single flagship user |
| Maintenance health | Maintainers, response to issues and security reports | One maintainer; unanswered security reports; an archived repository or a "maintenance mode" notice |
| License | The license, including model weights and data terms, and what an install pulls in: an open-source package can bring a component under a commercial or production license | Source-available terms restricting hosted use; a recent relicense; unclear model or data terms |
| Security and supply chain | Advisory history and provenance. For fast-moving dependencies: pin by digest, verify signatures, let fresh releases age, and prepare a rollback | Unsigned artifacts; typosquatting-prone names; weak transitive dependencies; install-time scripts |
| Fit with the stack | Runtime, platform, data formats, scale and latency, compliance, data residency; regions first, because a gap found late is expensive | It needs a platform, version or region the stack does not run in |
| Migration cost | Code and data changes or index rebuilds, the side-by-side period, tests, and the rollout and rollback plan | |
| Reversibility | The cost to undo; lock-in through proprietary formats or managed-only features. Keep the hard-to-change contract (interfaces, endpoints, identifiers) apart from the swappable product | One-way changes (data formats, schemas, vector dimensions) without stronger evidence |
| Team familiarity | Whether the team has run it before | |
| Cost | Cost per successful outcome at the expected scale, including idle and always-on charges and people's time; for self-hosted tools, the ongoing work: access, networking, sign-on, upgrades and billing | |
