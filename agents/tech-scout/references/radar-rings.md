# Technology radar rings

Portable principles for evaluating external technology. Nothing here describes a particular
organization, stack or system; the stack and its current state always come from the task.

| Ring | Meaning | Typical evidence |
|---|---|---|
| Adopt | The default choice for its problem in the given stack. Proven in comparable production use; operating cost and ownership are known. | First-hand results plus independent production reports. |
| Trial | Worth using in a bounded, reversible, real setting on lower-risk systems, such as a non-critical path or behind a switch. | Credible evidence under similar conditions, and a defined experiment. |
| Assess | Worth understanding. Read about it and prototype in isolation only. | Claims and early reports; no first-hand evidence yet. |
| Hold | Start no new use. Existing use moves off it when convenient. | A blocking finding, or a better option already at Trial or Adopt. |

Moving between rings:
- Assess to Trial: the hard constraints pass (license, security, data residency, regional
  availability, runtime, compliance); a source at tier 3 or better supports the claim under
  conditions close to the given workload; the decision, what done means, the stop conditions and
  the smallest worthwhile benefit are written down; the experiment is time-boxed, reversible and has
  a teardown step.
- Trial to Adopt: the experiment met its exit criteria with first-hand evidence; the learnings are
  written down; operating cost and ownership are known; maintenance health is good; the migration
  path for existing use is sized.
- Any ring to Hold: a blocking finding, such as an incompatible license, an unpatched critical
  vulnerability, abandoned maintenance, a failed trial, an end of support with no upgrade path, or a
  better option adopted. Name the replacement, if there is one, and what would lift the hold.
- Hold to Assess: the blocking finding is resolved, with evidence.
- Adopt down to Trial or Hold: maintenance declines, support ends without an upgrade path, a
  security incident occurs, or a better option reaches Adopt.
- Every move cites new evidence and records the date and the reason. Skip a ring only when the
  evidence covers both steps.
- Record rejected alternatives too, with why not now and the trigger that would reopen them.
- Give every item a re-evaluate-by date. Defaults: one month for Trial, three months for Assess, and
  six months for Adopt and Hold; sooner for fast-moving items and near an end-of-support date.
- A ring describes fit with the given stack, not general quality. The same item can be Adopt for one
  stack and Hold for another.
