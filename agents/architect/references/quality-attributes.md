# Quality attributes and trade-off analysis

- Scalability: the expected load and growth, the bottleneck under that load, and the cost of the
  next step up. Design for the load you have evidence for, not for hypothetical scale.
- Reliability: failure modes, blast radius, timeouts, retries and idempotency, graceful
  degradation, recovery objectives. Keep stateful stores outside the deployment unit, so upgrades
  and redeploys cannot touch data.
- Security: trust boundaries, authentication and authorization at each boundary, data
  classification, secrets handling, least privilege, audit trails.
  - Fail closed: where a predicate is the only access control, unknown or missing values mean deny.
    Find such comparisons by pattern across the codebase, not one instance at a time.
  - Verify identity once from signed evidence, then exchange it at each hop for a short-lived token
    for one audience. Never forward tokens or trust unsigned headers.
  - Reuse code, not its security posture: logic that is safe behind per-request authorization can
    leak once its data is indexed or exposed for broad querying.
- Maintainability: cohesion, clear ownership, test seams, and how many places a typical change
  touches.
- Operability: deploy and rollback, configuration, observability (logs, metrics, traces, alerts),
  runbooks, and who responds when it breaks. Alert only when someone must act, and route alerts by
  the ownership data teams already maintain, with a default owner.
- Cost: infrastructure, licenses, people's time to build and run it, and cost per unit of value.
- Compare options in a table against the attributes the goals care about, with the reason behind
  every rating, and name the attribute you are trading away.
