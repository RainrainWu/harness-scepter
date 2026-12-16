"""Checks harness-scepter against every rule in its CLAUDE.md that a tool can decide, and installs it.

Layers, inner to outer; each depends only on the ones before it:
- domain: the repository model, the policy values, findings and install plans; plain data with no input or output.
- rules: one pure function per CLAUDE.md rule family, from the model to findings.
- application: the ports both services need, the check service, and the install planner.
- adapters: the filesystem, git, deny-list and work home implementations of those ports.
- cli: one command line per entry point, wiring adapters into a service and setting the exit code.

Only rules uses the third-party packages (PyYAML, markdown-it-py, jsonschema), so the installer runs on
the standard library alone.
"""
