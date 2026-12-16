"""Rules for paths under ~/.claude-work: written as the home placeholder, which only the installer renders.

Messages never repeat the matched path: it can hold a home folder name, which the work-content scan
keeps out of logs.
"""

import re
from collections.abc import Iterator

from harness.entities.findings import Finding, error
from harness.entities.model import RepositorySnapshot
from harness.entities.policy import HOME_PLACEHOLDER

# Used as written, never rendered: the installer links skills, the profile, agent references and assets, and
# bots pull their own files from the repository.
UNRENDERED_PATH = re.compile(r"^(skills|bots|profile)/|^agents/[^/]+/(references|assets)/")
WORK_HOME_NAME = re.compile(r"\.claude-work(?![\w-])")
# An absolute path into ~/.claude-work, so one that names a home folder; ~/ and ${HOME}/ forms do not match.
HOME_FOLDER_WORK_PATH = re.compile(r"(?<![\w~$}.])/(?:[^/\n]+/)+?\.claude-work(?![\w-])")
PLACEHOLDER = re.compile(r"\{\{[A-Za-z_]+\}\}")

Line = tuple[str, int, str]


def check_work_home_paths(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    yield from _check_agent_definitions_write_no_literal_work_home(snapshot)
    yield from _check_agent_definitions_use_only_the_home_placeholder(snapshot)
    yield from _check_unrendered_files_lack_the_placeholder(snapshot)
    yield from _check_unrendered_files_name_no_home_folder(snapshot)


def _check_agent_definitions_write_no_literal_work_home(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    for path, number, line in _agent_definition_lines(snapshot):
        if WORK_HOME_NAME.search(line):
            yield error(path, number, f"writes a path under ~/.claude-work literally; write it as {HOME_PLACEHOLDER}")


def _check_agent_definitions_use_only_the_home_placeholder(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    for path, number, line in _agent_definition_lines(snapshot):
        for placeholder in PLACEHOLDER.findall(line):
            if placeholder != HOME_PLACEHOLDER:
                yield error(path, number, f"uses {placeholder}; scripts/install.py renders only {HOME_PLACEHOLDER}")


def _check_unrendered_files_lack_the_placeholder(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    for path, number, line in _unrendered_file_lines(snapshot):
        if HOME_PLACEHOLDER in line:
            yield error(
                path, number, f"uses {HOME_PLACEHOLDER}, which scripts/install.py renders only in agent definitions"
            )


def _check_unrendered_files_name_no_home_folder(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    for path, number, line in _unrendered_file_lines(snapshot):
        if HOME_FOLDER_WORK_PATH.search(line):
            yield error(
                path, number, "names a home folder; name the file instead, such as the work profile's CLAUDE.md"
            )


def _agent_definition_lines(snapshot: RepositorySnapshot) -> Iterator[Line]:
    for agent in snapshot.agents:
        if agent.definition is not None:
            for number, line in enumerate(agent.definition.lines, 1):
                yield agent.definition.path, number, line


def _unrendered_file_lines(snapshot: RepositorySnapshot) -> Iterator[Line]:
    for file in snapshot.tracked_text_files:
        if UNRENDERED_PATH.match(file.path):
            for number, line in enumerate(file.lines, 1):
                yield file.path, number, line
