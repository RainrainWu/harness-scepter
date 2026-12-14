"""Rules for paths under ~/.claude-work: written as the home placeholder, which only install.sh renders.

Messages never repeat the matched path: it can hold a home folder name, which the work-content scan
keeps out of logs.
"""

import re
from typing import Iterator

from harness_check.domain.findings import Finding, error
from harness_check.domain.model import RepositorySnapshot
from harness_check.rules.policy import HOME_PLACEHOLDER

INSTALLER_PATH = "install.sh"
INSTALLER_PLACEHOLDER_DECLARATION = f"readonly HOME_PLACEHOLDER='{HOME_PLACEHOLDER}'"
# install.sh links these into ~/.claude-work as they are, so a placeholder in them is never rendered.
UNRENDERED_PATH = re.compile(r"^(skills|bots|profile)/|^agents/[^/]+/references/")
LITERAL_WORK_HOME_PATH = re.compile(r"[^\s`'\"()]*\.claude-work(?![\w-])")


def check_work_home_paths(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    yield from _check_installer_declares_the_placeholder(snapshot)
    yield from _check_agent_definitions_use_the_placeholder(snapshot)
    yield from _check_unrendered_files_name_no_home_folder(snapshot)


def _check_installer_declares_the_placeholder(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    for file in snapshot.tracked_text_files:
        if file.path == INSTALLER_PATH and INSTALLER_PLACEHOLDER_DECLARATION not in file.lines:
            yield error(file.path, 1, f"must declare {INSTALLER_PLACEHOLDER_DECLARATION}, the placeholder agent definitions use")


def _check_agent_definitions_use_the_placeholder(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    for agent in snapshot.agents:
        if agent.definition is None:
            continue
        for number, line in enumerate(agent.definition.lines, 1):
            if LITERAL_WORK_HOME_PATH.search(line):
                yield error(agent.definition.path, number,
                            f"writes a path under ~/.claude-work literally; write it as {HOME_PLACEHOLDER}")


def _check_unrendered_files_name_no_home_folder(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    for file in snapshot.tracked_text_files:
        if not UNRENDERED_PATH.match(file.path):
            continue
        for number, line in enumerate(file.lines, 1):
            if HOME_PLACEHOLDER in line:
                yield error(file.path, number,
                            f"uses {HOME_PLACEHOLDER}, which install.sh renders only in agent definitions")
            if any(match.group(0).startswith("/") for match in LITERAL_WORK_HOME_PATH.finditer(line)):
                yield error(file.path, number, "names a home folder; name the file instead, such as the work profile's CLAUDE.md")
