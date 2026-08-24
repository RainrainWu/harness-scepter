---
name: feedback-fix-existing-tests-not-new
description: "Rain wants bug fixes to repair the existing tests that encoded the defect, not to add new test cases"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 9faf1545-9369-4fe1-87fd-36576dba6bea
  modified: 2026-08-22T00:43:47.443Z
---

When fixing a bug in `search-infra-connector`, do not add new test cases — find the existing tests whose assertions encoded the old (buggy) behaviour and rewrite them to assert the fixed behaviour. Rain interrupted a stalled-inference fix that was about to append three new tests to `tests/externals/test_elasticsearch.py`, with: "fix existing test cases, do not add new test cases."

**Why:** a defect that shipped almost always has a test asserting it. `test_experiment_scheme_reinfers_every_chunk` literally asserted that already-embedded chunks get re-sent for inference — the exact cause of the stall. Adding coverage alongside it leaves the wrong assertion in the suite and inflates the diff; the suite already had adjacent cases (batch-cap, failure-gate, test-scheme) covering the neighbouring behaviour. Same instinct as [[feedback-minimal-diff-local-style]].

**How to apply:** run the suite first and let the failures name the tests to repair. Fold the meaningful new assertions into those tests (rename them if the old name now lies) rather than creating siblings. If a branch of the fix genuinely has no existing test — e.g. a stall-guard comparison widened from `==` to `<=` — say so explicitly in the summary instead of writing one unasked.
