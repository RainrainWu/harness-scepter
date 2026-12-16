"""Unit tests for the rules and the service, on in-memory snapshots: no files, no git."""

import pytest

from harness.adapters.json_schema import JsonSchemaReader
from harness.adapters.markdown import MarkdownReader
from harness.entities.files import TextFile
from harness.entities.findings import Severity
from harness.entities.model import (
    ChangeSet,
    DenyList,
    DenyListTerms,
    DiagramFolder,
    RepositorySnapshot,
)
from harness.entities.policy import HOME_PLACEHOLDER
from harness.entities.rules.agents import check_agents
from harness.entities.rules.bots import check_souls
from harness.entities.rules.diagrams import check_diagram_changes, check_diagrams
from harness.entities.rules.layers import check_layers
from harness.entities.rules.repository import check_work_content
from harness.entities.rules.roster import check_roster
from harness.entities.rules.skills import check_skills
from harness.entities.rules.work_home import check_work_home_paths
from harness.entrypoints.check import render
from harness.use_cases.check import CheckService, check
from tests.samples import (
    AGENT_MD,
    CLAUDE_MD,
    REPORT_SPEC,
    SKILL_MD,
    SOUL_MD,
    StaticRepository,
    changed,
    messages,
    places,
    with_agent,
    with_agent_md,
    with_skill,
    with_skill_md,
)

CONTRACT_ORDER = "Contract has paragraphs Inputs, an optional Scope, Output and User gates, in that order"
SPEC_PATH = "skills/alpha/assets/report.schema.json"
SCHEMA = '"$schema": "https://json-schema.org/draft/2020-12/schema"'


def skill_findings(snapshot: RepositorySnapshot, text: str) -> list[str]:
    return messages(check_skills(with_skill_md(snapshot, text)))


def spec_findings(snapshot: RepositorySnapshot, text: str) -> list[str]:
    spec = TextFile(path=SPEC_PATH, text=text)
    return messages(check_skills(with_skill(snapshot, assets={"report.schema.json": spec})))


def agent_findings(snapshot: RepositorySnapshot, text: str) -> list[str]:
    return messages(check_agents(with_agent_md(snapshot, text)))


def test_a_valid_repository_without_a_deny_list_has_no_findings(snapshot):
    assert check(snapshot).findings == ()


class TestSkills:
    def test_body_over_the_limit(self, snapshot):
        assert "SKILL.md body is" in " ".join(skill_findings(snapshot, SKILL_MD + "- filler\n" * 60))

    def test_missing_link_and_unlinked_file(self, snapshot):
        found = skill_findings(
            snapshot, SKILL_MD.replace("references/practice__topic.md", "references/practice__other.md")
        )
        assert "links references/practice__other.md, which does not exist" in found
        assert "not linked from SKILL.md" in found

    def test_delegation_without_effort(self, snapshot):
        assert "a step that delegates to a sub-agent must name its effort" in skill_findings(
            snapshot, SKILL_MD.replace(" at high effort", "")
        )

    def test_reference_with_a_guide_suffix(self, snapshot):
        name = "practice__topic-guide.md"
        reference = TextFile(path=f"skills/alpha/references/{name}", text="# topic\n")
        modified = with_skill(
            with_skill_md(snapshot, SKILL_MD.replace("practice__topic.md", name)), references={name: reference}
        )
        assert messages(check_skills(modified)) == [
            "name a reference by its topic, without a -guide or -template suffix"
        ]

    def test_markdown_template_asset(self, snapshot):
        assets = {"report-template.md": TextFile(path="skills/alpha/assets/report-template.md", text="# report\n")}
        found = messages(check_skills(with_skill(snapshot, assets=assets)))
        assert "an output format is a JSON Schema named <artifact>.schema.json" in found

    def test_frontmatter_values_are_read_as_yaml(self, snapshot):
        quoted = SKILL_MD.replace("name: alpha", 'name: "alpha"  # quoted, with a comment')
        assert skill_findings(snapshot, quoted) == []
        as_text = SKILL_MD.replace("disable-model-invocation: true", 'disable-model-invocation: "true"')
        assert "frontmatter must set disable-model-invocation: true" in skill_findings(snapshot, as_text)

    def test_frontmatter_that_is_not_valid_yaml(self, snapshot):
        found = skill_findings(snapshot, SKILL_MD.replace("effort: medium", "effort: [medium"))
        assert any(message.startswith("frontmatter is not valid YAML") for message in found)

    def test_six_sections(self, snapshot):
        assert skill_findings(snapshot, SKILL_MD) == []
        bad = (
            SKILL_MD.replace("because the caller decides", "the caller decides")
            .replace("- Prefer the newest source, unless it is unverified.", "- Use the newest source.")
            .replace("Inputs: the link.", "- Prefer short output, unless asked.\n")
        )
        found = skill_findings(snapshot, bad)
        assert 'an invariant reads "Never …, because …"' in found
        assert 'a heuristic reads "Prefer …, unless …"' in found
        assert 'a "prefer … unless" rule belongs under Heuristics' in found
        bare = (
            SKILL_MD.replace("- Never post anything, because the caller decides.\n", "")
            .replace("- Prefer the newest source, unless it is unverified.", "Nothing here.")
            .replace("Output: the report.\n", "Scope: the repository.\n")
        )
        found = skill_findings(snapshot, bare)
        assert 'Invariants needs at least one "Never …, because …" rule' in found
        assert 'with no heuristics, write "None of its own:" and name the reference that holds the judgment' in found
        assert CONTRACT_ORDER in found
        none = SKILL_MD.replace(
            "- Prefer the newest source, unless it is unverified.",
            "None of its own: references/practice__topic.md holds the judgment.",
        )
        assert skill_findings(snapshot, none) == []
        assert "sections must be" in " ".join(skill_findings(snapshot, SKILL_MD.replace("## Invariants", "## Rules")))

    def test_a_heading_in_a_code_block_is_not_a_section(self, snapshot):
        fenced = SKILL_MD.replace("## Process\n", "## Process\n```markdown\n## Example\n- Use it.\n```\n")
        assert skill_findings(snapshot, fenced) == []

    def test_an_underlined_title_is_not_a_section(self, snapshot):
        underlined = SKILL_MD.replace("A report the caller can act on.", "A report the caller can act on.\n---")
        assert skill_findings(snapshot, underlined) == []

    def test_a_wrapped_rule_is_read_whole(self, snapshot):
        wrapped = SKILL_MD.replace(
            "- Never post anything, because the caller decides.",
            "- Never post anything,\n  because the caller decides.",
        )
        assert skill_findings(snapshot, wrapped) == []

    @pytest.mark.parametrize(
        "contract",
        [
            "Output: the report.\n\nInputs: the link.\n\nUser gates: stop when the link is missing.",
            "Inputs: the link.\n\nOutput\nthe report.\n\nUser gates: stop when the link is missing.",
        ],
        ids=["out of order", "bare label"],
    )
    def test_contract_paragraphs(self, snapshot, contract):
        text = SKILL_MD.replace(
            "Inputs: the link.\n\nOutput: the report.\n\nUser gates: stop when the link is missing.", contract
        )
        assert CONTRACT_ORDER in skill_findings(snapshot, text)

    def test_link_to_its_own_diagram(self, snapshot):
        assert "skills never link to their diagrams" in skill_findings(
            snapshot, SKILL_MD + "See docs/skills/alpha/main.svg\n"
        )


class TestSpecs:
    def test_not_valid_json_or_lacking_fields(self, snapshot):
        assert any(message.startswith("not valid JSON") for message in spec_findings(snapshot, "{"))
        found = spec_findings(snapshot, "{}")
        assert "a spec needs a title" in found
        assert "a spec's top level must have type object" in found

    def test_not_a_valid_json_schema(self, snapshot):
        found = spec_findings(
            snapshot,
            REPORT_SPEC.replace('"properties": {}', '"properties": {"name": {"title": "Name", "type": "strng"}}'),
        )
        assert any(message.startswith("not a valid JSON Schema at $.properties.name.type") for message in found)

    def test_a_template_and_unused_titles(self, snapshot):
        text = (
            f'{{{SCHEMA}, "title": "alpha report", "type": "object", "properties": {{"title": {{"type": "string"}}, '
            '"summary": {"title": "Summary", "type": "string"}}, "x-render": "{{summary}}"}'
        )
        assert "a spec with x-render renders by its template; drop the unused property titles" in spec_findings(
            snapshot, text
        )
        assert spec_findings(snapshot, text.replace('"title": "Summary", ', "")) == []

    def test_no_template_needs_property_titles(self, snapshot):
        text = (
            f'{{{SCHEMA}, "title": "alpha report", "type": "object", "properties": {{"items": {{"title": "Items", '
            '"type": "array", "items": {"type": "object", "properties": {"name": {"type": "string"}}}}}}'
        )
        assert "property name renders by its title, so it needs one (or the spec needs x-render)" in spec_findings(
            snapshot, text
        )
        assert spec_findings(snapshot, text.replace('"name": {', '"name": {"title": "Name", ')) == []


class TestAgents:
    def test_unlinked_misnamed_and_invalid_assets(self, snapshot):
        assets = dict(snapshot.agents[0].assets)
        assets["notes.json"] = TextFile(path="agents/worker/assets/notes.json", text="{}")
        assets["bad.schema.json"] = TextFile(path="agents/worker/assets/bad.schema.json", text="{")
        found = messages(check_agents(with_agent(snapshot, assets=assets)))
        assert f"not linked from worker.md as {HOME_PLACEHOLDER}/agents/worker/assets/notes.json" in found
        assert "an output format is a JSON Schema named <mode>.schema.json" in found
        assert any(message.startswith("not valid JSON") for message in found)

    def test_linking_a_missing_asset(self, snapshot):
        assert "links assets/run.schema.json, which does not exist" in messages(
            check_agents(with_agent(snapshot, assets={}))
        )

    def test_wrong_effort_and_memory(self, snapshot):
        found = agent_findings(
            snapshot, AGENT_MD.replace("effort: high", "effort: max").replace("memory: user", "memory: project")
        )
        assert "frontmatter must set effort: high" in found
        assert "sub-agent memory, when used, is memory: user" in found

    def test_naming_a_bot_or_skill(self, snapshot):
        notes = TextFile(
            path="agents/worker/references/practice__notes.md", text="Hand it to Umbrella, then run alpha.\n"
        )
        found = messages(check_agents(with_agent(snapshot, references={"practice__notes.md": notes})))
        assert len([message for message in found if message.startswith("names ")]) == 2

    def test_naming_a_bot_in_lowercase_or_in_an_asset(self, snapshot):
        notes = TextFile(path="agents/worker/references/practice__notes.md", text="# notes\n\nAsk umbrella.\n")
        spec = TextFile(
            path="agents/worker/assets/run.schema.json",
            text=REPORT_SPEC.replace('"alpha report"', '"Send it to Umbrella and run alpha"'),
        )
        found = messages(
            check_agents(
                with_agent(snapshot, references={"practice__notes.md": notes}, assets={"run.schema.json": spec})
            )
        )
        assert [message for message in found if message.startswith("names ")] == [
            "names umbrella; sub-agent files never name a bot, skill or other agent",
            "names Umbrella; sub-agent files never name a bot, skill or other agent",
            "names alpha; sub-agent files never name a bot, skill or other agent",
        ]

    def test_a_reference_that_is_not_markdown(self, snapshot):
        references = dict(snapshot.agents[0].references)
        references["notes.txt"] = TextFile(path="agents/worker/references/notes.txt", text="notes\n")
        references["practice__image.md"] = None
        found = messages(check_agents(with_agent(snapshot, references=references)))
        assert "name a reference <type>__<topic>.md, where type is criteria, method, practice, communication" in found
        assert "a reference must be UTF-8 text" in found

    def test_six_sections_and_rule_forms(self, snapshot):
        assert "sections must be" in " ".join(
            agent_findings(snapshot, AGENT_MD.replace("## Invariants", "## Boundaries"))
        )
        bad = AGENT_MD.replace("because the caller decides", "the caller decides").replace(
            "- Prefer the newest source, unless it is unverified.", "- Use the newest source."
        )
        assert 'an invariant reads "Never …, because …"' in agent_findings(snapshot, bad)
        assert 'a heuristic reads "Prefer …, unless …"' in agent_findings(snapshot, bad)

    def test_one_schema_per_mode(self, snapshot):
        assert "mode check needs assets/check.schema.json" in agent_findings(
            snapshot, AGENT_MD.replace("- Run: do the task and report.", "- Run: do the task.\n- Check: judge it.")
        )
        assert 'no mode run: list it in Responsibilities as "- Run: …"' in agent_findings(
            snapshot, AGENT_MD.replace("- Run: do the task and report.", "Runs the task.")
        )


class TestBotsAndRoster:
    def test_sections_out_of_order(self, snapshot):
        soul = TextFile(path="bots/umbrella/SOUL.md", text=SOUL_MD.replace("## Peer\n", "## Peers\n"))
        found = messages(check_souls(changed(snapshot, bots=(snapshot.bots[0].replace(soul=soul),))))
        assert found and found[0].startswith("sections must be")

    def test_roster_does_not_match_the_folders(self, snapshot):
        claude = TextFile(path="CLAUDE.md", text=CLAUDE_MD.replace("alpha", "alpha, ghost"))
        findings = list(check_roster(changed(snapshot, claude_md=claude)))
        assert messages(findings)[0].startswith("Skills roster lists")
        assert places(findings) == [("CLAUDE.md", 3)]

    def test_no_roster_section(self, snapshot):
        assert messages(check_roster(changed(snapshot, claude_md=TextFile(path="CLAUDE.md", text="## Rules\n")))) == [
            "CLAUDE.md has no Roster section"
        ]


class TestDiagrams:
    def test_source_without_an_export(self, snapshot):
        diagrams = {"alpha": snapshot.diagrams["alpha"].replace(exports=())}
        assert "no exported .svg next to this diagram source" in messages(
            check_diagrams(snapshot.replace(diagrams=diagrams))
        )

    @pytest.mark.parametrize(
        "tag, expected",
        [
            ("gone.md", ["names gone.md, which is not in skills/alpha"]),
            ("criteria__topic.md", ["names criteria__topic.md, which is not in skills/alpha"]),
            ("topic.md", ["names topic.md, which is not in skills/alpha"]),
            ("references/practice__topic.md", []),
        ],
        ids=["missing file", "whole name with underscores", "topic without its type", "path to a real file"],
    )
    def test_names_in_a_diagram(self, snapshot, tag, expected):
        source = TextFile(path="docs/skills/alpha/main.json", text=f'{{"tag": "{tag}"}}')
        diagrams = {"alpha": snapshot.diagrams["alpha"].replace(sources={"main": source})}
        assert messages(check_diagrams(snapshot.replace(diagrams=diagrams))) == expected

    def test_a_folder_without_a_skill(self, snapshot):
        diagrams = {**snapshot.diagrams, "gone": DiagramFolder(skill="gone")}
        assert messages(check_diagrams(snapshot.replace(diagrams=diagrams))) == [
            "no skill named gone; rename or remove this diagram folder"
        ]

    def test_skill_changed_without_its_diagram_warns(self, snapshot):
        changes = ChangeSet(base="main", changed_files=("skills/alpha/SKILL.md",))
        findings = list(check_diagram_changes(snapshot.replace(changes=changes)))
        assert [finding.severity for finding in findings] == [Severity.WARNING]


class TestWorkContent:
    def test_a_hit_fails_without_printing_the_term(self, snapshot):
        files = (TextFile(path="bots/umbrella/retro-log.md", text="talk to acme-internal\n"),)
        findings = list(
            check_work_content(
                snapshot.replace(tracked_text_files=files, deny_list=DenyListTerms(terms=("acme-internal",)))
            )
        )
        assert len(findings) == 1
        assert "acme-internal" not in render(findings[0])

    def test_a_term_in_a_diagram_counts_but_embedded_data_does_not(self, snapshot):
        diagram = TextFile(
            path="docs/skills/alpha/main.svg",
            text="<style>src: url(data:font/woff2;base64,xxACMEyy==)</style>\n<text>Acme</text>\n",
        )
        modified = snapshot.replace(tracked_text_files=(diagram,), deny_list=DenyListTerms(terms=("acme",)))
        assert places(check_work_content(modified)) == [("docs/skills/alpha/main.svg", 2)]


class TestWorkHome:
    MEMORY_LINE = AGENT_MD.split("\n").index(f"All memory lives in {HOME_PLACEHOLDER}/agent-memory/worker/.") + 1

    @pytest.mark.parametrize(
        "home",
        ["/Users/someone/.claude-work", "{{CLAUDE_WROK_HOME}}"],
        ids=["literal home folder", "mistyped placeholder"],
    )
    def test_agent_memory_path(self, snapshot, home):
        modified = with_agent_md(snapshot, AGENT_MD.replace(f"{HOME_PLACEHOLDER}/agent-memory", f"{home}/agent-memory"))
        assert places(check_work_home_paths(modified)) == [("agents/worker/worker.md", self.MEMORY_LINE)]

    @pytest.mark.parametrize(
        "text",
        [f"See {HOME_PLACEHOLDER}/CLAUDE.md.\n", "Run with CLAUDE_CONFIG_DIR=/Users/First Last/.claude-work\n"],
        ids=["placeholder", "home folder"],
    )
    def test_a_file_installed_unrendered(self, snapshot, text):
        shared = TextFile(path="bots/_shared/collaboration.md", text=text)
        assert places(check_work_home_paths(snapshot.replace(tracked_text_files=(shared,)))) == [
            ("bots/_shared/collaboration.md", 1)
        ]


class TestLayers:
    @staticmethod
    def layer_findings(snapshot, path, text):
        return places(check_layers(snapshot.replace(tracked_text_files=(TextFile(path=path, text=text),))))

    def test_inner_imports_and_the_standard_library_pass(self, snapshot):
        text = "import ast\nfrom harness.entities.model import RepositorySnapshot\n"
        assert self.layer_findings(snapshot, "scripts/harness/use_cases/check.py", text) == []

    def test_an_import_from_an_outer_layer_is_flagged(self, snapshot):
        text = "import ast\nfrom harness.adapters.markdown import MarkdownReader\n"
        assert self.layer_findings(snapshot, "scripts/harness/entities/rules/agents.py", text) == [
            ("scripts/harness/entities/rules/agents.py", 2)
        ]

    def test_a_third_party_package_outside_adapters_is_flagged(self, snapshot):
        findings = check_layers(
            snapshot.replace(
                tracked_text_files=(
                    TextFile(path="scripts/harness/entities/rules/specs.py", text="import jsonschema\n"),
                )
            )
        )
        assert messages(findings) == ["imports jsonschema, a third-party package; only adapters/ may"]

    def test_every_layer_may_import_pydantic(self, snapshot):
        text = "from pydantic import Field\n"
        assert self.layer_findings(snapshot, "scripts/harness/entities/model.py", text) == []

    def test_adapters_may_import_a_third_party_package(self, snapshot):
        assert self.layer_findings(snapshot, "scripts/harness/adapters/markdown.py", "import yaml\n") == []

    def test_a_relative_import_is_flagged(self, snapshot):
        assert self.layer_findings(snapshot, "scripts/harness/adapters/git.py", "from . import filesystem\n") == [
            ("scripts/harness/adapters/git.py", 1)
        ]

    def test_files_outside_the_layers_are_skipped(self, snapshot):
        assert self.layer_findings(snapshot, "scripts/tests/test_rules.py", "import pytest\n") == []


class NoChanges:
    def changed_since(self, base: str) -> ChangeSet:
        return ChangeSet(base=base, changed_files=("skills/alpha/SKILL.md",))


class StaticDenyList:
    def __init__(self, deny_list: DenyList):
        self._deny_list = deny_list

    def load(self) -> DenyList:
        return self._deny_list


class TestService:
    def test_runs_rules_on_the_snapshot_from_the_ports(self, snapshot):
        service = CheckService(
            StaticRepository(snapshot),
            NoChanges(),
            StaticDenyList(DenyListTerms(terms=("absent",))),
            MarkdownReader(),
            JsonSchemaReader(),
        )
        result = service.run("main")
        assert result.passed
        assert [finding.message.split(",")[0] for finding in result.warnings] == ["changed since main"]
        assert (result.skills, result.agents, result.bots) == (1, 1, 1)


REFERENCE_CASES = [
    (
        "notes.md",
        "# notes\n",
        "name a reference <type>__<topic>.md, where type is criteria, method, practice, communication",
    ),
    ("criteria__notes.md", "# notes\n\n- an item\n", "a Criteria reference judges with a table"),
    ("criteria__notes.md", "# notes\n\n```\n| a | b |\n|---|---|\n```\n", "a Criteria reference judges with a table"),
    ("criteria__notes.md", "# notes\n\n| a | b |\n|---|---|\n", None),
    (
        "practice__notes.md",
        "# notes\n\n| a | b |\n|---|---|\n",
        "only a Criteria reference uses tables; this one is Practice",
    ),
    ("method__notes.md", "# notes\n\n- a step\n", "a Method reference lists ordered steps"),
    ("method__notes.md", "# notes\n\n1. A step.\n", None),
    (
        "practice__notes.md",
        "# notes\n\n- an item\n\n1. A step.\n",
        "only a Method reference lists ordered steps; this one is Practice",
    ),
    (
        "criteria__notes.md",
        "# notes\n\n| a | b |\n|---|---|\n\n1. A step.\n",
        "only a Method reference lists ordered steps; this one is Criteria",
    ),
    ("practice__notes.md", "# notes\n\n```\n1. A step.\n```\n", None),
    ("communication__notes.md", "# notes\n\n- an item\n", None),
    (
        "communication__notes.md",
        "# notes\n\n| a | b |\n|---|---|\n",
        "only a Criteria reference uses tables; this one is Communication",
    ),
    (
        "communication__notes.md",
        "# notes\n\n1. A step.\n",
        "only a Method reference lists ordered steps; this one is Communication",
    ),
]
REFERENCE_IDS = [
    "no type",
    "criteria without a table",
    "table in a code block",
    "criteria with a table",
    "practice with a table",
    "method without steps",
    "method with steps",
    "practice with steps",
    "criteria with steps",
    "steps in a code block",
    "communication with items",
    "communication with a table",
    "communication with steps",
]


class TestReferenceTypes:
    @pytest.mark.parametrize("name, text, expected", REFERENCE_CASES, ids=REFERENCE_IDS)
    def test_agent_reference(self, snapshot, name, text, expected):
        notes = TextFile(path=f"agents/worker/references/{name}", text=text)
        modified = with_agent(
            with_agent_md(snapshot, AGENT_MD.replace("practice__notes.md", name)), references={name: notes}
        )
        found = messages(check_agents(modified))
        assert (expected in found) if expected else found == []

    @pytest.mark.parametrize("name, text, expected", REFERENCE_CASES, ids=REFERENCE_IDS)
    def test_skill_reference(self, snapshot, name, text, expected):
        reference = TextFile(path=f"skills/alpha/references/{name}", text=text)
        modified = with_skill(
            with_skill_md(snapshot, SKILL_MD.replace("practice__topic.md", name)), references={name: reference}
        )
        found = messages(check_skills(modified))
        assert (expected in found) if expected else found == []

    def test_a_skill_reference_that_is_not_markdown(self, snapshot):
        references = dict(snapshot.skills[0].references)
        references["practice__image.md"] = None
        found = messages(check_skills(with_skill(snapshot, references=references)))
        assert "a reference must be UTF-8 text" in found
