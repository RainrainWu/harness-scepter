#!/usr/bin/env python3
"""Install harness-scepter into the work configuration folder, ~/.claude-work by default.

Usage, from anywhere: python3 scripts/install.py [--work-home <folder>]
Symlinks profile/CLAUDE.md and skills, and renders each agent definition with this machine's
expanded path in place of the home placeholder, linking its references and assets back to this
repository. Safe to re-run; re-run it after pulling a change to an agent definition. Real files and
folders are never overwritten, and only the agents an earlier install put there are replaced; when
anything would be, it prints why and installs nothing. The code lives in harness_check/ with the
checker: planning in application/installation.py, the disk in adapters/work_home.py.
"""

import sys

from harness_check.cli import install

if __name__ == "__main__":
    sys.exit(install())
