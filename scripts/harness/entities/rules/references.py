"""Rules for every reference, a skill's or an agent's: its type in its name, and the form that type allows.

A reference is one type: Criteria judges or looks up with a table, Method lists ordered steps, Practice groups
items with their reasons, and Communication says how the output's text reaches its reader. Only a Criteria
reference uses tables and only a Method reference lists ordered steps, so every procedure a skill or agent
follows can be found by name.
"""

import re
from collections.abc import Iterator

from harness.entities.files import Document
from harness.entities.findings import Finding, error
from harness.entities.policy import REFERENCE_TYPES

REFERENCE_NAME = re.compile(
    "(" + "|".join(reference_type.lower() for reference_type in REFERENCE_TYPES) + r")__[a-z0-9-]+\.md"
)


def check_reference(path: str, name: str, document: Document | None) -> Iterator[Finding]:
    """A reference's name is <type>__<topic>.md, and its content has the form its type allows."""
    match = REFERENCE_NAME.fullmatch(name)
    if match is None:
        yield error(
            path,
            1,
            "name a reference <type>__<topic>.md, where type is "
            + ", ".join(reference_type.lower() for reference_type in REFERENCE_TYPES),
        )
        return
    if re.search(r"-(guide|template)\.md$", name):
        yield error(path, 1, "name a reference by its topic, without a -guide or -template suffix")
    if document is None:
        yield error(path, 1, "a reference must be UTF-8 text")
        return
    reference_type = match.group(1).capitalize()
    if reference_type == "Criteria" and not document.tables:
        yield error(path, 1, "a Criteria reference judges with a table")
    if reference_type != "Criteria" and document.tables:
        yield error(path, document.tables[0], f"only a Criteria reference uses tables; this one is {reference_type}")
    if reference_type == "Method" and not document.ordered_lists:
        yield error(path, 1, "a Method reference lists ordered steps")
    if reference_type != "Method" and document.ordered_lists:
        yield error(
            path,
            document.ordered_lists[0],
            f"only a Method reference lists ordered steps; this one is {reference_type}",
        )
