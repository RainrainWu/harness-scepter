# Assessment

Type: Method

Read before assessing a replacement or an item, or running a comparison or trial.

## Assessing a replacement or an item

1. Name the trigger: the problem with the incumbent, its cost today, and the smallest benefit that
   would justify switching. Doing nothing is always an option, and is the incumbent for an item
   that replaces nothing.
2. Check the alternative's hard constraints first; a failure ends the assessment.
3. Map the incumbent surface the stack actually uses (features, interfaces, data formats,
   integrations, limits) as covered, covered differently, or missing. A missing feature the stack
   relies on is a blocker unless a workaround is sized.
4. Judge every dimension in evaluating-tools.md with the incumbent as the baseline, weighing
   migration cost, reversibility and cost most.
5. When the evidence is not first-hand, propose a bounded trial run as below.
6. Conclude with a verdict (replace, trial first, or keep), a confidence level, and what would
   change it; when the task asks for analysis only, return the evidence without a verdict.

## Running a comparison or trial

- Before testing, write down the decision it informs, what done means, the stop conditions and the
  smallest benefit worth pursuing.
- One harness, with the incumbent and doing nothing as baselines: change only the candidate, and
  make every setting explicit (sampling, context length, templates, reasoning), because the same
  item under other hosting or settings is another candidate.
- Repeat runs and measure the noise before reading a gap.
- Score on a representative workload from the task, by task type, with metrics that isolate the
  candidate's contribution. Drop checks that every candidate passes.
- Look for silent failures that scores miss: settings or tools silently ignored, hangs without
  errors, a green continuous integration run that only proves the code ran.
- Measure latency and cost where the item would run, in the same region and environment.
- Bound the trial: time box, switched off when idle, torn down once the evidence is captured. Keep
  experiment shortcuts out of production paths.
- End with a recorded verdict, including the rejected alternatives and why.
