"""The check entry point: parse arguments, wire the adapters into the use case, print findings, set the exit code."""

import argparse
import os
import sys
from collections.abc import Sequence
from pathlib import Path

from harness.adapters.deny_list import EnvironmentDenyList
from harness.adapters.filesystem import FilesystemRepository
from harness.adapters.git import GitError, GitRepository
from harness.adapters.json_schema import JsonSchemaReader
from harness.adapters.markdown import MarkdownReader
from harness.entities.findings import Finding, Severity
from harness.use_cases.check import CheckService


def main(argv: Sequence[str] | None = None, root: Path | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check harness-scepter against its CLAUDE.md rules.")
    parser.add_argument("--base", help="git ref to compare against for diagram-change warnings")
    parser.add_argument(
        "--require-deny-list",
        action="store_true",
        help="fail, instead of skipping the work-content scan, when no deny list is set or it is empty",
    )
    arguments = parser.parse_args(argv)

    root = root or Path(__file__).resolve().parents[3]
    git = GitRepository(root)
    service = CheckService(
        FilesystemRepository(root, git.tracked_paths),
        git,
        EnvironmentDenyList(os.environ, root),
        MarkdownReader(),
        JsonSchemaReader(),
    )
    try:
        result = service.run(arguments.base, require_deny_list=arguments.require_deny_list)
    except GitError as failure:
        print(f"error: {failure}", file=sys.stderr)
        return 1

    for finding in result.warnings:
        print(render(finding))
    for finding in result.errors:
        print(render(finding))
    if not result.passed:
        print(f"{len(result.errors)} violation(s).", file=sys.stderr)
        return 1
    print(f"OK: {result.skills} skills, {result.agents} agents, {result.bots} bots checked.")
    return 0


def render(finding: Finding) -> str:
    """One line per finding: path:line: message for an error, warning: path: message for a warning."""
    if finding.severity is Severity.WARNING:
        return f"warning: {finding.path}: {finding.message}" if finding.path else f"warning: {finding.message}"
    return f"{finding.path}:{finding.line}: {finding.message}"
