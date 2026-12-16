"""Rules for agents/<name>/: frontmatter, length, sections, modes, links, output specs and isolation.

The links are to the agent's references and assets.
"""

import re
from collections.abc import Iterator, Sequence
from re import Pattern

from harness.entities.files import Document, text_files
from harness.entities.findings import Finding, error
from harness.entities.model import AgentFolder, RepositorySnapshot
from harness.entities.policy import (
    AGENT_EFFORT,
    AGENT_LINK_PREFIX,
    AGENT_MEMORY,
    AGENT_MODEL,
    AGENT_SECTIONS,
    REFERENCE_TYPES,
)
from harness.entities.rules.sections import check_body, check_links, check_rule_forms, folder_files
from harness.entities.rules.specs import check_specs


def check_agents(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    for agent in snapshot.agents:
        others = [name for name in snapshot.agent_names if name != agent.name]
        yield from _check_agent(
            snapshot, agent, _forbidden_names(others + list(snapshot.skill_names), snapshot.bot_names)
        )


def _forbidden_names(lowercase_names: Sequence[str], bot_names: Sequence[str]) -> Pattern[str] | None:
    """Skill and agent names as written; bot names in any case, since prose capitalizes them or not."""
    alternatives = [re.escape(name) for name in lowercase_names]
    alternatives += [f"(?i:{re.escape(name)})" for name in bot_names]
    if not alternatives:
        return None
    return re.compile(r"(?<![\w-])(" + "|".join(alternatives) + r")(?![\w-])")


def _check_agent(
    snapshot: RepositorySnapshot, agent: AgentFolder, forbidden_names: Pattern[str] | None
) -> Iterator[Finding]:
    if agent.definition is None:
        yield error(agent.path, 1, f"missing {agent.name}.md")
        return
    definition = agent.definition
    document = snapshot.document(definition)
    yield from _check_frontmatter(agent, document)
    yield from check_body(document, "agent definition", AGENT_SECTIONS)
    if document.section_names == AGENT_SECTIONS:
        yield from check_rule_forms(document)
        yield from _check_modes(agent, document)

    prefix = f"{AGENT_LINK_PREFIX}{agent.name}/"
    linked = {
        f"references/{name}" for name in re.findall(re.escape(prefix) + r"references/([\w-]+\.md)", definition.text)
    }
    linked |= {
        f"assets/{name}" for name in re.findall(re.escape(prefix) + r"assets/([\w-]+(?:\.[a-z]+)+)", definition.text)
    }
    yield from check_links(
        document, agent.path, linked, folder_files(agent.references, agent.assets), lambda file: f" as {prefix}{file}"
    )
    yield from check_specs(snapshot, agent.path, agent.assets, "mode")
    for name in sorted(agent.references):
        reference = agent.references[name]
        yield from _check_reference_type(
            f"{agent.path}/references/{name}", name, None if reference is None else snapshot.document(reference)
        )

    if forbidden_names is not None:
        for file in (definition, *text_files(agent.references), *text_files(agent.assets)):
            for number, line in enumerate(file.lines, 1):
                for match in forbidden_names.finditer(line):
                    yield error(
                        file.path,
                        number,
                        f"names {match.group(1)}; sub-agent files never name a bot, skill or other agent",
                    )


def _check_frontmatter(agent: AgentFolder, document: Document) -> Iterator[Finding]:
    path, fields = document.file.path, document.fields
    name = fields.get("name")
    if name != agent.name:
        yield error(path, 2, f"name must be {agent.name}")
    elif not re.fullmatch(r"[a-z]+(-[a-z]+)*", agent.name):
        yield error(path, 2, "name uses lowercase letters and hyphens only")
    if fields.get("model") != AGENT_MODEL:
        yield error(path, 1, f"frontmatter must set model: {AGENT_MODEL}")
    if fields.get("effort") != AGENT_EFFORT:
        yield error(path, 1, f"frontmatter must set effort: {AGENT_EFFORT}")
    if "memory" in fields and fields["memory"] != AGENT_MEMORY:
        yield error(path, 1, f"sub-agent memory, when used, is memory: {AGENT_MEMORY}")


REFERENCE_NAME = re.compile(
    "(" + "|".join(reference_type.lower() for reference_type in REFERENCE_TYPES) + r")__[a-z0-9-]+\.md"
)
MODE_ITEM = re.compile(r"([A-Z][a-z]+(?: [a-z]+)*): ")


def _check_modes(agent: AgentFolder, document: Document) -> Iterator[Finding]:
    """One assets/<mode>.schema.json for each "- <Mode>: …" item in Responsibilities, and no other."""
    modes: dict[str, int] = {}
    for item in document.section("Responsibilities").items:
        match = MODE_ITEM.match(item.text)
        if match:
            modes[match.group(1).lower().replace(" ", "-")] = item.line
    for mode, mode_line in modes.items():
        if f"{mode}.schema.json" not in agent.assets:
            yield error(document.file.path, mode_line, f"mode {mode} needs assets/{mode}.schema.json")
    for name in sorted(agent.assets):
        asset_mode = name.removesuffix(".schema.json")
        if asset_mode != name and asset_mode not in modes:
            yield error(
                f"{agent.path}/assets/{name}",
                1,
                f'no mode {asset_mode}: list it in Responsibilities as "- {asset_mode.capitalize()}: …"',
            )


def _check_reference_type(path: str, name: str, document: Document | None) -> Iterator[Finding]:
    """A reference's name starts with its type; only Criteria uses tables, and Method lists ordered steps."""
    match = REFERENCE_NAME.fullmatch(name)
    if match is None:
        yield error(
            path,
            1,
            "name a reference <type>__<topic>.md, where type is "
            + ", ".join(reference_type.lower() for reference_type in REFERENCE_TYPES),
        )
        return
    if document is None:
        yield error(path, 1, "a reference must be UTF-8 text")
        return
    reference_type = match.group(1).capitalize()
    if reference_type == "Criteria" and not document.tables:
        yield error(path, 1, "a Criteria reference judges with a table")
    if reference_type != "Criteria" and document.tables:
        yield error(path, document.tables[0], f"only a Criteria reference uses tables; this one is {reference_type}")
    if reference_type == "Method" and not document.has_ordered_list:
        yield error(path, 1, "a Method reference lists ordered steps")
