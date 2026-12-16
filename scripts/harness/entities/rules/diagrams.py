"""Rules for docs/skills/<skill>/: every skill has diagrams, shown in the README, naming real files."""

import re
from collections.abc import Iterator

from harness.entities.findings import Finding, error, warning
from harness.entities.model import DiagramFolder, RepositorySnapshot
from harness.entities.rules.text import line_of

# A file a diagram names: a whole name, so criteria__severity.md is never read as severity.md.
FILE_NAME = re.compile(r"(?<![\w.-])[a-z0-9][\w-]*(?:\.schema\.json|\.md)\b")


def check_diagrams(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    bot_files = {name for bot in snapshot.bots for name in bot.file_names}
    readme = snapshot.readme
    for skill in snapshot.skills:
        folder = snapshot.diagrams.get(skill.name, DiagramFolder(skill=skill.name))
        if not folder.sources:
            yield error(f"{skill.path}/SKILL.md", 1, f"no diagram: add docs/skills/{skill.name}/<mode>.json and .svg")
        skill_files = set(skill.references) | set(skill.assets)
        for mode in sorted(folder.sources):
            source = folder.sources[mode]
            if mode not in folder.exports:
                yield error(source.path, 1, "no exported .svg next to this diagram source")
            if f"docs/skills/{skill.name}/{mode}.svg" not in readme.text:
                yield error(readme.path, 1, f"README does not show docs/skills/{skill.name}/{mode}.svg")
            for name in sorted(set(FILE_NAME.findall(source.text))):
                if name not in skill_files and name not in bot_files:
                    yield error(
                        source.path, line_of(source.text, name), f"names {name}, which is not in skills/{skill.name}"
                    )
        for mode in sorted(set(folder.exports) - set(folder.sources)):
            yield error(f"docs/skills/{skill.name}/{mode}.svg", 1, "no .json source for this diagram")
        if f"skills/{skill.name}/SKILL.md" not in readme.text:
            yield error(readme.path, 1, f"README's Skills section has no entry for {skill.name}")
    for name in sorted(set(snapshot.diagrams) - set(snapshot.skill_names)):
        yield error(f"docs/skills/{name}", 1, f"no skill named {name}; rename or remove this diagram folder")


def check_diagram_changes(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    """Warn when a skill's SKILL.md changed since the base while none of its diagrams did."""
    changes = snapshot.changes
    if changes is None:
        return
    if changes.error:
        yield error(".", 1, f"cannot compare with {changes.base}: {changes.error}")
        return
    for skill in snapshot.skills:
        if f"{skill.path}/SKILL.md" in changes.changed_files and not any(
            path.startswith(f"docs/skills/{skill.name}/") for path in changes.changed_files
        ):
            yield warning(
                f"changed since {changes.base}, but no diagram under docs/skills/{skill.name}/ did; "
                f"regenerate it if the process, inputs, gates, agents or outputs changed",
                path=f"{skill.path}/SKILL.md",
            )
