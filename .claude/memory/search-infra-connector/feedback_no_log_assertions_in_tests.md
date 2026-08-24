---
name: feedback-no-log-assertions-in-tests
description: Never assert on log output in tests; assert on returned values or exception context instead
metadata: 
  node_type: memory
  type: feedback
  originSessionId: d75c0816-def0-4b39-a3f2-440abf8e3d9f
  modified: 2026-08-23T23:07:12.626Z
---

Do not write test assertions against log records (e.g. `structlog.testing.capture_logs`
checks on `event`/field values), even though some existing tests in this repo do it.

**Why:** Logs are observability output, not contract — asserting on them couples tests to
wording and field layout that is expected to change freely.

**How to apply:** Assert on return values or on the structured context of raised
`IngestionError` subclasses (see [[feedback-minimal-diff-local-style]]). If a code path only
logs and returns nothing observable, leave it untested rather than reaching for the log
stream, and don't add new tests just to cover the log line
([[feedback-fix-existing-tests-not-new]]).
