"""The check command line: parse arguments, wire the adapters into the service, print findings, set the exit code."""

import argparse
import os
import sys
from pathlib import Path
from typing import Optional, Sequence

from harness.adapters.deny_list import EnvironmentDenyList
from harness.adapters.filesystem import FilesystemRepository
from harness.adapters.git import GitError, GitRepository
from harness.application.service import CheckService


def main(argv: Optional[Sequence[str]] = None, root: Optional[Path] = None) -> int:
    parser = argparse.ArgumentParser(description="Check harness-scepter against its CLAUDE.md rules.")
    parser.add_argument("--base", help="git ref to compare against for diagram-change warnings")
    parser.add_argument("--require-deny-list", action="store_true",
                        help="fail, instead of skipping the work-content scan, when no deny list is set or it is empty")
    arguments = parser.parse_args(argv)

    root = root or Path(__file__).resolve().parents[3]
    git = GitRepository(root)
    service = CheckService(FilesystemRepository(root, git.tracked_paths), git, EnvironmentDenyList(os.environ, root))
    try:
        result = service.run(arguments.base, require_deny_list=arguments.require_deny_list)
    except GitError as failure:
        print(f"error: {failure}", file=sys.stderr)
        return 1

    for finding in result.warnings:
        print(finding.render())
    for finding in result.errors:
        print(finding.render())
    if not result.passed:
        print(f"{len(result.errors)} violation(s).", file=sys.stderr)
        return 1
    print(f"OK: {result.skills} skills, {result.agents} agents, {result.bots} bots checked.")
    return 0
