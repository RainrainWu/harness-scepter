# Investigation method

Portable principles for investigating anomalies. Nothing here describes a particular organization,
stack or system; the systems and their current state always come from the task.

1. Observe: record the symptom exactly as reported and as measured: the error text, the first and
   last timestamps, the affected scope, and what still works. Write down the question you are
   answering. Anything the task calls established is a claim to verify at the source.
2. Hypothesize: list every plausible cause, including "no real problem" (noise or instrumentation).
3. Test: for each hypothesis, name an observation that would confirm it and one that would rule it
   out, then run the cheapest check that tells the hypotheses apart.
4. Conclude: accept the hypothesis that explains all the evidence, including what did not happen;
   name its confirming check, and keep the runners-up with their status.

Differential diagnosis: keep a table of hypotheses against evidence (supports, contradicts,
untested). One solid contradicting fact outweighs several supporting ones. Revisit the table when
new evidence arrives, and drop a hypothesis only when evidence rules it out.
