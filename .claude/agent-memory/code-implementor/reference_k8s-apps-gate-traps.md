---
name: k8s-apps-gate-traps
description: In 9fin/k8s-apps, `mise run validate` fails locally because Homebrew's gettext envsubst shadows the a8m envsubst mise pins — environmental, not your change
metadata:
  type: reference
  repo: k8s-apps
---

The `validate` task in `mise.toml` pipes through a bare `envsubst -no-unset`, expecting the
`envsubst = "1.4.3"` (a8m/envsubst) Go tool mise pins. Homebrew's GNU gettext `envsubst` at
`/opt/homebrew/bin` wins on `PATH` (ahead of the mise shim, still true 2026-10-12) and answers
`envsubst: invalid option -- 'n'`. Front-loading the mise install dir does not help — mise rebuilds
`PATH` for the task. CI is unaffected.

**How to apply:** confirm it is environmental by running `mise run validate` in the unmodified
primary clone; for real signal, re-run the task body from a scratchpad script resolving each binary
with `mise which`. Do not edit the repo for it.

(The task's former missing `--config .fluxschema.yml` is fixed on `main`; `flux-schema validate`
now loads the repo config.)

See [[bash-tool-environment-traps]] for the other way a local gate lies.
