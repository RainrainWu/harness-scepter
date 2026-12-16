"""The install command line: parse arguments, wire the adapters into the install use case, print, set the exit code."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from harness.adapters.filesystem import FilesystemRepository
from harness.adapters.work_home import FilesystemWorkHome
from harness.entities.installation import AGENTS
from harness.use_cases.install import InstallService


def main(argv: Sequence[str] | None = None, root: Path | None = None) -> int:
    parser = argparse.ArgumentParser(description="Install harness-scepter into the work configuration folder.")
    parser.add_argument(
        "--work-home",
        type=Path,
        default=Path.home() / ".claude-work",
        help="the work configuration folder (default: ~/.claude-work)",
    )
    arguments = parser.parse_args(argv)

    root = (root or Path(__file__).resolve().parents[3]).resolve()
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
        source = f"{root}/agents/{agent.name}/{agent.name}.md"
        print(f"{work_home / AGENTS / agent.name / agent.name}.md rendered from {source}")
    print(
        f"Start bot sessions with CLAUDE_CONFIG_DIR={work_home}, so agents, skills and agent memory resolve under it."
    )
    return 0
