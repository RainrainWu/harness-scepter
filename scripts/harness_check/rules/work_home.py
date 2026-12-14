"""Rules for paths under ~/.claude-work: written as the home placeholder, which only install.sh renders."""

import re
from typing import Iterator

from harness_check.domain.findings import Finding, error
from harness_check.domain.model import RepositorySnapshot
from harness_check.rules.policy import HOME_PLACEHOLDER

INSTALLER_PATH = "install.sh"
# install.sh links these into ~/.claude-work as they are, so a placeholder in them is never rendered.
UNRENDERED_PATH = re.compile(r"^(skills|bots|profile)/|^agents/[^/]+/references/")
LITERAL_WORK_HOME_PATH = re.compile(r"[^\s`'\"()]*\.claude-work\b[^\s`'\"()]*")


def check_work_home_paths(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    yield from _check_installer_renders_the_placeholder(snapshot)
    yield from _check_agent_definitions_use_the_placeholder(snapshot)
    yield from _check_unrendered_files_lack_the_placeholder(snapshot)


def _check_installer_renders_the_placeholder(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    for file in snapshot.tracked_text_files:
        if file.path == INSTALLER_PATH and HOME_PLACEHOLDER not in file.text:
            yield error(file.path, 1, f"does not render {HOME_PLACEHOLDER}, which agent definitions use")


def _check_agent_definitions_use_the_placeholder(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    for agent in snapshot.agents:
        if agent.definition is None:
            continue
        for number, line in enumerate(agent.definition.lines, 1):
            for match in LITERAL_WORK_HOME_PATH.finditer(line):
                yield error(agent.definition.path, number,
                            f"writes {match.group(0).rstrip('.,;:')}; write paths under ~/.claude-work as {HOME_PLACEHOLDER}")


def _check_unrendered_files_lack_the_placeholder(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    for file in snapshot.tracked_text_files:
        if not UNRENDERED_PATH.match(file.path):
            continue
        for number, line in enumerate(file.lines, 1):
            if HOME_PLACEHOLDER in line:
                yield error(file.path, number,
                            f"uses {HOME_PLACEHOLDER}, which install.sh renders only in agent definitions")
