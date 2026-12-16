"""Command lines: parse arguments, wire the adapters into a service, print the outcome, set the exit code."""

import argparse
import os
import sys
from pathlib import Path
from typing import Optional, Sequence

from harness_check.adapters.deny_list import EnvironmentDenyList
from harness_check.adapters.filesystem import FilesystemRepository
from harness_check.adapters.git import GitError, GitRepository
from harness_check.adapters.work_home import FilesystemWorkHome
from harness_check.application.installation import AGENTS, InstallService
from harness_check.application.service import CheckService


def main(argv: Optional[Sequence[str]] = None, root: Optional[Path] = None) -> int:
    parser = argparse.ArgumentParser(description="Check harness-scepter against its CLAUDE.md rules.")
    parser.add_argument("--base", help="git ref to compare against for diagram-change warnings")
    arguments = parser.parse_args(argv)

    root = root or Path(__file__).resolve().parents[2]
    git = GitRepository(root)
    service = CheckService(FilesystemRepository(root, git.tracked_paths), git, EnvironmentDenyList(os.environ, root))
    try:
        result = service.run(arguments.base)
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


def install(argv: Optional[Sequence[str]] = None, root: Optional[Path] = None) -> int:
    parser = argparse.ArgumentParser(description="Install harness-scepter into the work configuration folder.")
    parser.add_argument("--work-home", type=Path, default=Path.home() / ".claude-work",
                        help="the work configuration folder (default: ~/.claude-work)")
    arguments = parser.parse_args(argv)

    root = (root or Path(__file__).resolve().parents[2]).resolve()
    # Expanded and resolved, because this exact path is rendered into every agent definition.
    work_home = arguments.work_home.expanduser().resolve()
    service = InstallService(FilesystemRepository(root, lambda: ()), FilesystemWorkHome(work_home), str(root))
    plan = service.run()

    for message in plan.warnings:
        print(f"warning: {message}", file=sys.stderr)
    for message in plan.problems:
        print(f"error: {message}", file=sys.stderr)
    if not plan.allowed:
        print("Nothing was installed.", file=sys.stderr)
        return 1
    for link in plan.links:
        print(f"{work_home / link.link} -> {link.target}")
    for agent in plan.agents:
        print(f"{work_home / AGENTS / agent.name / agent.name}.md rendered from {root}/agents/{agent.name}/{agent.name}.md")
    print(f"Start bot sessions with CLAUDE_CONFIG_DIR={work_home}, so agents, skills and agent memory resolve under it.")
    return 0
