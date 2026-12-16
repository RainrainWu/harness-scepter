#!/usr/bin/env python3
"""Check harness-scepter against every rule in its CLAUDE.md that a tool can decide.

Usage, from the repository root: uv run scripts/check.py [--base <git ref>] [--require-deny-list]
Prints one line per violation as path:line: message, and exits 1 when any is found.
With --base, also warns about skills whose SKILL.md changed since that ref while their diagrams
did not. Warnings never fail the run.
Set HARNESS_DENY_LIST to a file of work-content terms (one per line, # for comments) kept outside
this repository to scan for them; without it, the scan is skipped with a notice, unless
--require-deny-list makes a missing or empty list fail the run.
The rules this script cannot decide still rest on CLAUDE.md. The code lives in harness/, in Clean
Architecture's rings entities, use_cases, adapters and entrypoints; tests are in scripts/tests/.
"""

import sys

from harness.entrypoints.check import main

if __name__ == "__main__":
    sys.exit(main())
