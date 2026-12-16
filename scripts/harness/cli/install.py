"""The install command line.

It imports only the standard library and the layers the installer needs, so a host runs it with
plain python3, without the checker's dependencies.
"""

import argparse
import sys
from pathlib import Path
from typing import Optional, Sequence

from harness.adapters.filesystem import FilesystemRepository
from harness.adapters.work_home import FilesystemWorkHome
from harness.application.installation import InstallService
from harness.domain.installation import AGENTS


def main(argv: Optional[Sequence[str]] = None, root: Optional[Path] = None) -> int:
    parser = argparse.ArgumentParser(description="Install harness-scepter into the work configuration folder.")
    parser.add_argument("--work-home", type=Path, default=Path.home() / ".claude-work",
                        help="the work configuration folder (default: ~/.claude-work)")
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
        print(f"{work_home / AGENTS / agent.name / agent.name}.md rendered from {root}/agents/{agent.name}/{agent.name}.md")
    print(f"Start bot sessions with CLAUDE_CONFIG_DIR={work_home}, so agents, skills and agent memory resolve under it.")
    return 0
