"""Checks harness-scepter against every rule in its CLAUDE.md that a tool can decide.

Layers, inner to outer; each depends only on the ones before it:
- domain: the repository model and the finding type, plain data with no input or output.
- rules: one pure function per CLAUDE.md rule family, from the model to findings.
- application: the ports the checks need and the service that runs every rule.
- adapters: the filesystem, git and deny-list implementations of those ports.
- cli: parses arguments, wires adapters into the service, prints findings and sets the exit code.
"""
