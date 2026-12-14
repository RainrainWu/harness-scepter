"""Command line: parse arguments, wire the adapters into the service, print findings, set the exit code."""

import argparse
import os
import sys
from pathlib import Path
from typing import Optional, Sequence

from harness_check.adapters.deny_list import EnvironmentDenyList
from harness_check.adapters.filesystem import FilesystemRepository
from harness_check.adapters.git import GitRepository
from harness_check.application.service import CheckService


def main(argv: Optional[Sequence[str]] = None, root: Optional[Path] = None) -> int:
    parser = argparse.ArgumentParser(description="Check harness-scepter against its CLAUDE.md rules.")
    parser.add_argument("--base", help="git ref to compare against for diagram-change warnings")
    args = parser.parse_args(argv)

    root = root or Path(__file__).resolve().parents[2]
    git = GitRepository(root)
    service = CheckService(FilesystemRepository(root, git.tracked_paths), git, EnvironmentDenyList(os.environ, root))
    result = service.run(args.base)

    for finding in result.warnings:
        print(finding.render())
    for finding in result.errors:
        print(finding.render())
    if not result.passed:
        print(f"{len(result.errors)} violation(s).", file=sys.stderr)
        return 1
    print(f"OK: {result.skills} skills, {result.agents} agents, {result.bots} bots checked.")
    return 0
