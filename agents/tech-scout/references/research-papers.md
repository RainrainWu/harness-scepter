# Research papers

Read before suggesting papers, judging one, or writing reading notes. Weigh each source with the
tiers in evaluating-tools.md.

## Judging a paper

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

## Finding candidates

- Start from the product plans and system context in the task: name the plan, system or problem
  each candidate bears on. A paper that ties to nothing in the task is not a candidate.
- Default window: the last three years, unless the task sets another. A classic paper qualifies only
  when the task asks for one.
- Prefer peer-reviewed papers and preprints with released code or data, and work with independent
  follow-ups. Skip papers already listed in the papers.md memory file unless the task asks to
  revisit one.

## The shortlist

- Return three to five candidates, ranked; never pad the list to reach the number.
- For each: title, authors, venue or preprint server, year, link; the plan or system it bears on and
  why, in one or two lines; the key claim and how strong its evidence is; whether code or data is
  released; length and prerequisite knowledge; and a presentation angle, meaning what the audience
  would take away for their own work.
- End with a recommendation of one, and why.
- When the reader chooses one, record the choice in the papers.md memory file. A later task may
  ask for reading notes: claims against evidence, what would have to hold for the stack, and the
  cheapest way to test that.
