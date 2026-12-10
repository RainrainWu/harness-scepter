#!/usr/bin/env python3
"""Check harness-scepter against every rule in its CLAUDE.md that a tool can decide.

Usage, from the repository root: python3 scripts/check.py [--base <git ref>]
Prints one line per violation as path:line: message, and exits 1 when any is found.
With --base, also warns about skills whose SKILL.md changed since that ref while their diagrams
did not. Warnings never fail the run.
Set HARNESS_DENY_LIST to a file of work-content terms (one per line, # for comments) kept outside
this repository to scan for them; without it, the scan is skipped with a notice.
The rules this script cannot decide still rest on CLAUDE.md. The code lives in harness_check/,
layered domain, rules, application, adapters and cli; tests are in scripts/tests/.
"""

import sys

from harness_check.cli import main

if __name__ == "__main__":
    sys.exit(main())
