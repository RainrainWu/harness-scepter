# Evaluation dimensions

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
