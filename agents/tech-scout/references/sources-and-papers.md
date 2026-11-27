# Sources and papers

## Source credibility tiers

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

## Reading papers

- Separate the claims (abstract, conclusion) from the evidence (tables, figures, ablations), and note
  which claims the experiments actually test.
- Compare the experimental conditions with the use case in the task: data domain and language,
  scale, hardware, latency and cost budget, and the evaluation metric.
- Check the baselines: are they current and tuned, and do ablations isolate the claimed
  contribution?
- Judge reproducibility: released code, weights and data; reported hyperparameters, seeds and
  variance; independent replications.
- Watch for selective reporting: a single dataset, a hand-picked metric, results without variance,
  or a method tuned to a benchmark.
- Translate the result into the given stack: state what would have to be true for it to hold there,
  and the cheapest way to test that.
