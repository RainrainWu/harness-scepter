# Evolutionary change

- Incremental migration: move in steps that each leave the system working, with a way back.
- The strangler pattern: route traffic through a seam, grow the new path behind it, and retire the
  old path piece by piece.
- Feature flags: ship dark, release gradually, and remove the flag once the change has settled. Know
  what each flag gates and what it does not.
- Rollback paths: every step states how to undo it, including its data. Use expand and contract for
  schema and contract changes: add the new form, move readers and writers, then remove the old form.
- When correctness matters, run old and new side by side and compare their outputs before switching.
- Decommission in small changes that remove each dependant before its dependency, keeping every
  merge green. Protect stateful resources before removing them from code, and remove configuration
  only after the code that reads it.
