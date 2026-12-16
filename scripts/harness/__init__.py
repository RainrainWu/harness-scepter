"""Checks harness-scepter against every rule in its CLAUDE.md that a tool can decide, and installs it.

Clean Architecture's four rings, inner to outer; each imports only its own ring and the ones inside it:
- entities: the repository model, the policy values, findings and install plans, and in rules/ one pure
  function per CLAUDE.md rule family; no input or output.
- use_cases: the ports, the check use case and the install planner.
- adapters: the implementations of those ports: the filesystem, git, the deny list, the work home,
  and the Markdown and JSON Schema readers.
- entrypoints: one command line per entry point, wiring adapters into a use case, printing and
  setting the exit code.
Code that implements a port is an adapter; code that implements none is an entry point.

Only adapters import third-party packages (PyYAML, markdown-it-py, jsonschema), and the installer's
adapter imports none, so the installer runs on the standard library alone. entities/rules/layers.py
checks all of this.
"""
