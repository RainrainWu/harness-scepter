# Evaluating tools

Read before judging an item, assessing a replacement, or running any test or comparison.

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

Check each, with its warning signs:
- Maturity: stable major version, interface-stability promises, production use at a comparable
  scale, release history. Warning: frequent breaking changes before 1.0, a single flagship user.
- Maintenance health: release cadence, active maintainers, time to answer issues and security
  reports, governance and funding. Warning: one maintainer, unanswered security reports, an
  archived repository or a "maintenance mode" notice.
- License: exact identifier, fit with the intended use and distribution, copyleft obligations,
  relicensing history; for models and datasets, the terms of the weights and data and any usage
  restrictions. Check what an install pulls in: an open-source package can bring a component under
  a commercial or production license. Warning: source-available terms restricting hosted use, a
  recent relicense, unclear model or data terms.
- Security and supply chain: advisory history and time to fix, signed releases and provenance, a
  software bill of materials, dependency tree health, install-time scripts, a security policy. For
  fast-moving dependencies, pin by digest, verify signatures, let fresh releases age, and prepare a
  rollback. Warning: unsigned artifacts, typosquatting-prone names, weak transitive dependencies.
- Fit with the stack: language and runtime versions, platform and deployment model, data formats
  and protocols, scale and latency, compliance, data residency, regional availability, integration
  points. Check regions first; a gap found late is expensive. Warning: it needs a platform, version
  or region the stack does not run in.
- Migration cost: code changes, data migration or index rebuilds, the side-by-side period, tests,
  and the rollout and rollback plan.
- Reversibility: the cost to undo; lock-in through proprietary formats or managed-only features.
  Keep the hard-to-change contract (interfaces, endpoints, identifiers) apart from the swappable
  product. One-way changes (data formats, schemas, vector dimensions) need stronger evidence.
- Team familiarity: existing skills, learning curve, documentation, community help.
- Cost: cost per successful outcome at the expected scale, covering setup, licenses, infrastructure,
  idle and always-on charges, and people's time. For self-hosted tools, count the ongoing work:
  access, networking, sign-on, upgrades and billing.

## Assessing a replacement

1. Name the trigger: the problem with the incumbent, its cost today, and the smallest benefit that
   would justify switching. Doing nothing is always an option.
2. Check the alternative's hard constraints first; a failure ends the assessment.
3. Map the incumbent surface the stack actually uses (features, interfaces, data formats,
   integrations, limits) as covered, covered differently, or missing. A missing feature the stack
   relies on is a blocker unless a workaround is sized.
4. Judge every dimension above with the incumbent as the baseline, weighing migration cost,
   reversibility and cost most.
5. When the evidence is not first-hand, propose a bounded trial run as below.
6. Conclude with a verdict (replace, trial first, or keep), a confidence level, and what would
   change it.

## Running a comparison or trial

- Before testing, write down the decision it informs, what done means, the stop conditions and the
  smallest benefit worth pursuing.
- One harness: identical inputs, prompts, judges and settings, only the component under test
  changing, the incumbent and doing nothing as baselines. Make every default explicit (sampling,
  context length, templates, reasoning settings); the same item under other hosting or settings is
  another candidate.
- Repeat runs and measure the noise before reading a gap.
- Score on a representative workload from the task, by task type, with metrics that isolate the
  candidate's contribution. Drop checks that every candidate passes.
- Look for silent failures that scores miss: settings or tools silently ignored, hangs without
  errors, a green continuous integration run that only proves the code ran.
- Measure latency and cost where the item would run, in the same region and environment.
- Bound the trial: time box, public or synthetic data, scoped credentials, switched off when idle,
  torn down once the evidence is captured. Keep experiment shortcuts out of production paths.
- End with a recorded verdict, including the rejected alternatives and why.
