# Running a comparison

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
