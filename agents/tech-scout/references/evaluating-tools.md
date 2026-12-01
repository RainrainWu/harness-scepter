# Evaluating tools

Read before judging an item, assessing a replacement, or running any test or comparison.

## Weighing sources

1. Peer-reviewed papers
2. Preprints
3. Official documentation and changelogs
4. Vendor blogs
5. Community discussion

Use the tier as a starting weight, not a verdict.
- A proof of concept in the project itself outranks every tier on questions of fit, and outweighs
  scoring features on paper.
- Lower the weight for a conflict of interest (a vendor benchmarking its own product), for age, and
  for conditions unlike the given workload. Raise it for independent replication.
- For what a product offers today (features, versions, regions, limits), the vendor's official
  documentation and changelog are the authority. Then verify the claims that matter (rate limits,
  regions, retention, throughput) empirically and list what stays unconfirmed.
- Community discussion is most useful for failure reports and migration stories. An absence of
  complaints is not evidence of quality.
- Record the date you read every web source; pages change.

## Evaluation dimensions

Check each dimension and note the warning signs.
- Maturity: a stable major version, promises about interface stability, production use at a
  comparable scale, release history. Warning signs: frequent breaking changes before a 1.0 release,
  a single flagship user.
- Maintenance health: release cadence, number of active maintainers, time to answer issues and
  security reports, governance and funding. Warning signs: one maintainer, unanswered security
  reports, an archived repository or a "maintenance mode" notice.
- License: the exact license identifier, compatibility with the intended use and distribution,
  copyleft obligations, any history of relicensing; for models and datasets, the license of the
  weights and the data, and any usage restrictions. Check what an installation actually pulls in:
  an open-source package can bring in a component under a commercial or production license.
  Warning signs: source-available terms that restrict hosted use, a recent relicense, unclear model
  or data terms.
- Security and supply chain: advisory history and time to fix, signed releases and build
  provenance, a software bill of materials, the size and health of the dependency tree, install-time
  scripts, a published security policy. For fast-moving dependencies, pin by digest, verify
  signatures, let fresh releases age before taking them, and prepare a rollback before rolling out.
  Warning signs: unsigned artifacts, names open to typosquatting, many weakly maintained transitive
  dependencies.
- Fit with the stack: language and runtime versions, platform and deployment model, data formats
  and protocols, scale and latency envelope, compliance, data residency and regional availability,
  integration points. Check regions early; a gap found late is expensive. Warning sign: it needs a
  platform, version or region the stack does not run in.
- Migration cost: code changes, data migration or rebuilding indexes, a period of running old and
  new side by side, test effort, rollout and rollback plan.
- Reversibility: how to undo the change and at what cost; lock-in through proprietary formats or
  managed-only features. Keep the hard-to-change contract (interface, endpoint, identifiers)
  separate from the swappable product. Warning sign: a one-way change to data, schema or format.
- Team familiarity: existing skills, learning curve, documentation quality, community help.
- Cost: cost per successful outcome, including setup, operations and people's time; licenses or
  subscriptions; infrastructure; idle and always-on charges; cost at the expected scale. For
  self-hosted tools, count the ongoing work: access, networking, sign-on, upgrades and billing.

Pitfalls:
- Overgeneralizing: treating one success or failure, in another context, as a rule for this stack.
- Confusing availability with capability: a listed feature, model or region still has to work for
  the given account, plan and constraints. Quota is not capacity, and an access failure does not
  prove a product is missing.
- Finding regional or residency gaps late, after the rest of the evaluation is done.
- Underestimating the ongoing operations of a self-hosted tool.

## Assessing a replacement

Judge the alternative on every dimension above first; these steps add what is specific to replacing
an incumbent.

1. Name the trigger: the problem with the incumbent, what it costs today, and the smallest benefit
   that would justify switching. Doing nothing is always an option.
2. Check the hard constraints of the alternative before anything else; a failure ends the assessment.
3. Map the incumbent's surface that the stack actually uses (features, interfaces, data formats,
   integrations, limits) and mark each as covered, covered differently, or missing in the
   alternative. A missing feature the stack relies on is a blocker unless a workaround is sized.
4. Size the migration: code changes, data migration or index rebuilds, the side-by-side period,
   tests, and the rollout and rollback plan. Separate the hard-to-change contract (interfaces,
   endpoints, identifiers) from the swappable product.
5. Weigh reversibility: one-way changes (data formats, schemas, vector dimensions, managed-only
   features) need stronger evidence than choices you can undo.
6. Compare the cost of ownership at the expected scale: licenses, infrastructure, idle charges,
   operations and people's time, with the incumbent as the baseline.
7. Propose a bounded trial when the evidence is not first-hand: the decision it informs, the
   workload, the exit criteria, the stop conditions, the time box and the teardown. Follow
   "Running a comparison" below.
8. Conclude with a verdict (replace, trial first, or keep), a confidence level, and what would change
   the verdict.

Pitfall: ignoring migration cost, meaning weighing the end state but not the path to it, the
side-by-side period, or the ongoing cost of operating it.

## Running a comparison

- Before testing, write down the decision it informs, what done means, the stop conditions and the
  smallest benefit worth pursuing.
- Use one harness: identical inputs, prompts, judges and settings, with only the component under
  test changing and the incumbent as the baseline.
- Make every default explicit (sampling, context length, templates, reasoning settings). The same
  item under different hosting or settings is a different candidate.
- Repeat runs and measure the noise before reading a gap between candidates.
- Score on a representative workload from the task, broken down by task type, with metrics that
  isolate the candidate's contribution. Drop checks that every candidate passes.
- Look for silent failures that scores miss: settings or tools silently ignored, hangs without
  errors, a green continuous integration run that only proves the code ran.
- Measure latency and cost where the item would run, in the same region and environment.
- Bound the trial: time box, public or synthetic data, scoped credentials, switched off when idle,
  torn down once the evidence is captured. Keep experiment shortcuts out of production paths.
- End with a recorded verdict, including the rejected alternatives and why.

Pitfalls:
- Trusting benchmarks alone: vendor benchmarks, synthetic workloads and leaderboard scores rarely
  match the given workload.
- Comparing candidates on invisible defaults that differ between providers.
- Trusting scores that miss silent failures.
- Letting experiment shortcuts leak into production paths.
- Ending a proof of concept without a recorded verdict, or leaving its resources running.
