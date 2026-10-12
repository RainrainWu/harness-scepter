---
name: terraform-fmt-comment-breaks-alignment
description: terraform fmt aligns `=` only within runs of consecutive assignment lines, so a comment inserted mid-file reflows every line below it, and a nested `{ … }` value suppresses alignment entirely
metadata:
  type: reference
---

`terraform fmt` (hclwrite `formatCells`) aligns `=` only within runs of consecutive lines that
each contain an assignment. Any line without one — a `#` comment, a blank line, or a map key
whose value is a `{ … }` block — closes the run, so everything below realigns to the longest key
in the new, shorter run. Observed in `chat-retrieval`
`terraform/langfuse/env/staging/eu-west-1/config.tfvars`: a comment after a 41-char key reflowed
the five tail lines from column 43 to 36. The block-value case is why `locals` maps in
`aws-ssm-parameters` get exactly one space before `=` regardless of key length — adding a longer
key never reflows them.

Consequences:
- Comment + mid-file placement + zero reflow are not simultaneously satisfiable. Pick two.
- To minimise reflow, place the new line where the run's longest key is short, or append with no
  comment above it. On AIH-387 the reviewer then deleted the comment outright, the run re-merged
  and the churn vanished — the reflow is fully reversible.
- Never hand-align or hand-pad. Write the new lines with a single space, let `pre-commit`'s
  `terraform_fmt` hook rewrite and fail once, then accept its output and re-run. Running
  `terraform fmt` directly is off-limits under the implementer brief's Hard rule 7; Rain asked
  for it this way explicitly.
