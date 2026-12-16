"""Unit tests for the rules and the service, on in-memory snapshots: no files, no git.

Run from the repository root: python3 -m unittest discover -s scripts/tests -t scripts
"""

import unittest
from dataclasses import replace

from harness_check.application.service import CheckService, check
from harness_check.domain.findings import Severity
from harness_check.domain.model import (AgentFolder, BotFolder, ChangeSet, DenyList, DiagramFolder,
                                        RepositorySnapshot, SkillFolder, TextFile)
from harness_check.rules import (check_agents, check_diagram_changes, check_diagrams, check_roster,
                                 check_skills, check_souls, check_work_content, check_work_home_paths)
from harness_check.rules.policy import HOME_PLACEHOLDER

SKILL_MD = """---
name: alpha
disable-model-invocation: true
effort: medium
---

# alpha

## Goal
A report the caller can act on.

## Invariants
- Never post anything, because the caller decides.

## Contract
Inputs: the link.

Output: the report.

User gates: stop when the link is missing.

## Process
1. Send worker one task at high effort with the input.
2. Write the report to assets/report.schema.json.

## Heuristics
- Prefer the newest source, unless it is unverified.

## References
- references/topic.md: read first.
- assets/report.schema.json: read before writing.
"""

REPORT_SPEC = ('{"$schema": "https://json-schema.org/draft/2020-12/schema", '
               '"title": "alpha report", "type": "object", "properties": {}}')

AGENT_MD = f"""---
name: worker
model: claude-opus-5-5
effort: high
memory: user
---

## Responsibilities
You are worker.
- Run: do the task and report.

## Invariants
- Never push, because the caller decides.

## Heuristics
- Prefer the newest source, unless it is unverified.

## Memories
All memory lives in {HOME_PLACEHOLDER}/agent-memory/worker/.

## Communication
Lead with the conclusion.

## References
- {HOME_PLACEHOLDER}/agents/worker/references/practice__notes.md: when needed.
- {HOME_PLACEHOLDER}/agents/worker/assets/run.schema.json: when returning.
"""

SOUL_MD = "# Umbrella\n\n## Scope\n## Peer\n## Initiative\n## Delivery\n## Iteration\n"

CLAUDE_MD = """## Roster
- Bots (created): Umbrella
- Skills (created): alpha
- Sub-agents (created): worker

## Settled decisions
"""


def valid_snapshot() -> RepositorySnapshot:
    skill = SkillFolder("alpha", TextFile("skills/alpha/SKILL.md", SKILL_MD),
                        {"topic.md": TextFile("skills/alpha/references/topic.md", "# topic\n")},
                        {"report.schema.json": TextFile("skills/alpha/assets/report.schema.json", REPORT_SPEC)})
    agent = AgentFolder("worker", TextFile("agents/worker/worker.md", AGENT_MD),
                        {"practice__notes.md": TextFile("agents/worker/references/practice__notes.md", "# notes\n")},
                        {"run.schema.json": TextFile("agents/worker/assets/run.schema.json",
                                                     REPORT_SPEC.replace("alpha report", "worker run"))})
    bot = BotFolder("umbrella", TextFile("bots/umbrella/SOUL.md", SOUL_MD), ("SOUL.md", "retro-log.md"))
    diagram = DiagramFolder("alpha", {"main": TextFile("docs/skills/alpha/main.json", '{"tag": "topic.md"}')}, ("main",))
    readme = TextFile("README.md", "skills/alpha/SKILL.md docs/skills/alpha/main.svg\n")
    return RepositorySnapshot((skill,), (agent,), (bot,), {"alpha": diagram}, readme,
                              TextFile("CLAUDE.md", CLAUDE_MD))


def with_skill_md(snapshot, text):
    skill = replace(snapshot.skills[0], skill_md=TextFile("skills/alpha/SKILL.md", text))
    return replace(snapshot, skills=(skill,))


def messages(findings):
    return [finding.message for finding in findings]


class ValidRepository(unittest.TestCase):
    def test_a_valid_repository_has_no_findings_besides_the_skipped_scan(self):
        result = check(valid_snapshot())
        self.assertEqual(result.errors, ())
        self.assertEqual(messages(result.warnings), [
            "work-content scan skipped: set HARNESS_DENY_LIST to a deny-list file outside this repository"])


class SkillRules(unittest.TestCase):
    def test_body_over_the_limit(self):
        snapshot = with_skill_md(valid_snapshot(), SKILL_MD + "- filler\n" * 60)
        self.assertIn("SKILL.md body is", " ".join(messages(check_skills(snapshot))))

    def test_missing_link_and_unlinked_file(self):
        snapshot = with_skill_md(valid_snapshot(), SKILL_MD.replace("references/topic.md", "references/other.md"))
        found = messages(check_skills(snapshot))
        self.assertIn("links references/other.md, which does not exist", found)
        self.assertIn("not linked from SKILL.md", found)

    def test_delegation_without_effort(self):
        snapshot = with_skill_md(valid_snapshot(), SKILL_MD.replace(" at high effort", ""))
        self.assertIn("a step that delegates to a sub-agent must name its effort", messages(check_skills(snapshot)))

    def test_reference_with_a_guide_suffix(self):
        snapshot = valid_snapshot()
        skill = replace(snapshot.skills[0], references={"topic-guide.md": TextFile("x", "")})
        found = messages(check_skills(replace(snapshot, skills=(skill,))))
        self.assertIn("name a reference by its topic, without a -guide or -template suffix", found)

    def test_markdown_template_asset(self):
        snapshot = valid_snapshot()
        skill = snapshot.skills[0]
        assets = {"report-template.md": TextFile("skills/alpha/assets/report-template.md", "# report\n")}
        found = messages(check_skills(replace(snapshot, skills=(replace(skill, assets=assets),))))
        self.assertIn("an output format is a JSON Schema named <artifact>.schema.json", found)

    def test_spec_that_is_not_valid_json_or_lacks_fields(self):
        snapshot = valid_snapshot()
        skill = snapshot.skills[0]
        broken = {"report.schema.json": TextFile("skills/alpha/assets/report.schema.json", "{")}
        found = messages(check_skills(replace(snapshot, skills=(replace(skill, assets=broken),))))
        self.assertTrue(any(message.startswith("not valid JSON") for message in found))
        bare = {"report.schema.json": TextFile("skills/alpha/assets/report.schema.json", "{}")}
        found = messages(check_skills(replace(snapshot, skills=(replace(skill, assets=bare),))))
        self.assertIn("a spec needs a title", found)
        self.assertIn("a spec's top level must have type object", found)

    def test_spec_with_a_template_and_unused_titles(self):
        snapshot = valid_snapshot()
        skill = snapshot.skills[0]
        text = ('{"$schema": "https://json-schema.org/draft/2020-12/schema", "title": "alpha report", '
                '"type": "object", "properties": {"title": {"type": "string"}, '
                '"summary": {"title": "Summary", "type": "string"}}, "x-render": "{{summary}}"}')
        spec = {"report.schema.json": TextFile("skills/alpha/assets/report.schema.json", text)}
        found = messages(check_skills(replace(snapshot, skills=(replace(skill, assets=spec),))))
        self.assertIn("a spec with x-render renders by its template; drop the unused property titles", found)
        fixed = {"report.schema.json": TextFile("skills/alpha/assets/report.schema.json",
                                                text.replace('"title": "Summary", ', ""))}
        self.assertEqual(messages(check_skills(replace(snapshot, skills=(replace(skill, assets=fixed),)))), [])

    def test_spec_without_a_template_needs_property_titles(self):
        snapshot = valid_snapshot()
        skill = snapshot.skills[0]
        text = ('{"$schema": "https://json-schema.org/draft/2020-12/schema", "title": "alpha report", '
                '"type": "object", "properties": {"items": {"title": "Items", "type": "array", '
                '"items": {"type": "object", "properties": {"name": {"type": "string"}}}}}}')
        spec = {"report.schema.json": TextFile("skills/alpha/assets/report.schema.json", text)}
        found = messages(check_skills(replace(snapshot, skills=(replace(skill, assets=spec),))))
        self.assertIn("property name renders by its title, so it needs one (or the spec needs x-render)", found)
        fixed = {"report.schema.json": TextFile("skills/alpha/assets/report.schema.json",
                                                text.replace('"name": {', '"name": {"title": "Name", '))}
        self.assertEqual(messages(check_skills(replace(snapshot, skills=(replace(skill, assets=fixed),)))), [])

    def test_six_sections(self):
        good = SKILL_MD
        self.assertEqual(messages(check_skills(with_skill_md(valid_snapshot(), good))), [])
        bad = (good.replace("because the caller decides", "the caller decides")
                   .replace("- Prefer the newest source, unless it is unverified.", "- Use the newest source.")
                   .replace("Inputs: the link.", "- Prefer short output, unless asked.\n"))
        found = messages(check_skills(with_skill_md(valid_snapshot(), bad)))
        self.assertIn('an invariant reads "Never …, because …"', found)
        self.assertIn('a heuristic reads "Prefer …, unless …"', found)
        self.assertIn('a "prefer … unless" rule belongs under Heuristics', found)
        bare = (good.replace("- Never post anything, because the caller decides.\n", "")
                    .replace("- Prefer the newest source, unless it is unverified.", "Nothing here.")
                    .replace("Output: the report.\n", "Scope: the repository.\n"))
        found = messages(check_skills(with_skill_md(valid_snapshot(), bare)))
        self.assertIn('Invariants needs at least one "Never …, because …" rule', found)
        self.assertIn('with no heuristics, write "None of its own:" and name the reference that holds the judgment', found)
        self.assertIn("Contract has paragraphs Inputs, an optional Scope, Output and User gates, in that order", found)
        none = good.replace("- Prefer the newest source, unless it is unverified.",
                            "None of its own: references/topic.md holds the judgment.")
        self.assertEqual(messages(check_skills(with_skill_md(valid_snapshot(), none))), [])
        misordered = good.replace("## Invariants", "## Rules")
        self.assertIn("sections must be", " ".join(messages(check_skills(with_skill_md(valid_snapshot(), misordered)))))

    def test_contract_paragraphs_out_of_order(self):
        misordered = SKILL_MD.replace("Inputs: the link.\n\nOutput: the report.", "Output: the report.\n\nInputs: the link.")
        self.assertIn("Contract has paragraphs Inputs, an optional Scope, Output and User gates, in that order",
                      messages(check_skills(with_skill_md(valid_snapshot(), misordered))))

    def test_a_bare_contract_label_is_a_finding_not_a_crash(self):
        bare = SKILL_MD.replace("Output: the report.", "Output")
        self.assertIn("Contract has paragraphs Inputs, an optional Scope, Output and User gates, in that order",
                      messages(check_skills(with_skill_md(valid_snapshot(), bare))))

    def test_link_to_its_own_diagram(self):
        snapshot = with_skill_md(valid_snapshot(), SKILL_MD + "See docs/skills/alpha/main.svg\n")
        self.assertIn("skills never link to their diagrams", messages(check_skills(snapshot)))


class AgentRules(unittest.TestCase):
    def test_unlinked_misnamed_and_invalid_assets(self):
        snapshot = valid_snapshot()
        assets = dict(snapshot.agents[0].assets)
        assets["notes.json"] = TextFile("agents/worker/assets/notes.json", "{}")
        assets["bad.schema.json"] = TextFile("agents/worker/assets/bad.schema.json", "{")
        agent = replace(snapshot.agents[0], assets=assets)
        found = messages(check_agents(replace(snapshot, agents=(agent,))))
        self.assertIn(f"not linked from the definition as {HOME_PLACEHOLDER}/agents/worker/assets/notes.json", found)
        self.assertIn("an output format is a JSON Schema named <mode>.schema.json", found)
        self.assertTrue(any(message.startswith("not valid JSON") for message in found))

    def test_linking_a_missing_asset(self):
        snapshot = valid_snapshot()
        agent = replace(snapshot.agents[0], assets={})
        found = messages(check_agents(replace(snapshot, agents=(agent,))))
        self.assertIn("links assets/run.schema.json, which does not exist", found)

    def test_wrong_effort_and_memory(self):
        snapshot = valid_snapshot()
        text = AGENT_MD.replace("effort: high", "effort: max").replace("memory: user", "memory: project")
        agent = replace(snapshot.agents[0], definition=TextFile("agents/worker/worker.md", text))
        found = messages(check_agents(replace(snapshot, agents=(agent,))))
        self.assertIn("frontmatter must set effort: high", found)
        self.assertIn("sub-agent memory, when used, is memory: user", found)

    def test_naming_a_bot_or_skill(self):
        snapshot = valid_snapshot()
        notes = TextFile("agents/worker/references/practice__notes.md", "Hand it to Umbrella, then run alpha.\n")
        agent = replace(snapshot.agents[0], references={"practice__notes.md": notes})
        found = messages(check_agents(replace(snapshot, agents=(agent,))))
        self.assertEqual(len([m for m in found if m.startswith("names ")]), 2)


    def test_naming_a_bot_in_lowercase_or_in_an_asset(self):
        snapshot = valid_snapshot()
        notes = TextFile("agents/worker/references/practice__notes.md", "# notes\n\nAsk umbrella.\n")
        spec = TextFile("agents/worker/assets/run.schema.json",
                        REPORT_SPEC.replace('"alpha report"', '"Send it to Umbrella and run alpha"'))
        agent = replace(snapshot.agents[0], references={"practice__notes.md": notes}, assets={"run.schema.json": spec})
        found = [m for m in messages(check_agents(replace(snapshot, agents=(agent,)))) if m.startswith("names ")]
        self.assertEqual(found, ["names umbrella; sub-agent files never name a bot, skill or other agent",
                                 "names Umbrella; sub-agent files never name a bot, skill or other agent",
                                 "names alpha; sub-agent files never name a bot, skill or other agent"])

    def test_a_reference_that_is_not_markdown(self):
        snapshot = valid_snapshot()
        references = dict(snapshot.agents[0].references)
        references["notes.txt"] = TextFile("agents/worker/references/notes.txt", "notes\n")
        references["practice__image.md"] = None
        agent = replace(snapshot.agents[0], references=references)
        found = messages(check_agents(replace(snapshot, agents=(agent,))))
        self.assertIn("name a reference <type>__<topic>.md, where type is criteria, method, practice", found)
        self.assertIn("a reference must be UTF-8 text", found)

    def test_six_sections_and_rule_forms(self):
        snapshot = valid_snapshot()
        def found(text):
            agent = replace(snapshot.agents[0], definition=TextFile("agents/worker/worker.md", text))
            return messages(check_agents(replace(snapshot, agents=(agent,))))
        self.assertIn("sections must be", " ".join(found(AGENT_MD.replace("## Invariants", "## Boundaries"))))
        bad = (AGENT_MD.replace("because the caller decides", "the caller decides")
                       .replace("- Prefer the newest source, unless it is unverified.", "- Use the newest source."))
        self.assertIn('an invariant reads "Never …, because …"', found(bad))
        self.assertIn('a heuristic reads "Prefer …, unless …"', found(bad))

    def test_reference_type(self):
        snapshot = valid_snapshot()
        def found(name, text):
            notes = TextFile(f"agents/worker/references/{name}", text)
            definition = AGENT_MD.replace("practice__notes.md", name)
            agent = replace(snapshot.agents[0], references={name: notes},
                            definition=TextFile("agents/worker/worker.md", definition))
            return messages(check_agents(replace(snapshot, agents=(agent,))))
        self.assertTrue(any(m.startswith("name a reference <type>__<topic>.md") for m in found("notes.md", "# notes\n")))
        self.assertIn("a Criteria reference judges with a table", found("criteria__notes.md", "# notes\n\n- an item\n"))
        self.assertIn("only a Criteria reference uses tables; this one is Practice",
                      found("practice__notes.md", "# notes\n\n| a | b |\n"))
        self.assertIn("a Method reference lists ordered steps", found("method__notes.md", "# notes\n\n- a step\n"))
        self.assertEqual(found("method__notes.md", "# notes\n\n1. A step.\n"), [])

    def test_one_schema_per_mode(self):
        snapshot = valid_snapshot()
        text = AGENT_MD.replace("- Run: do the task and report.", "- Run: do the task.\n- Check: judge it.")
        agent = replace(snapshot.agents[0], definition=TextFile("agents/worker/worker.md", text))
        self.assertIn("mode check needs assets/check.schema.json",
                      messages(check_agents(replace(snapshot, agents=(agent,)))))
        text = AGENT_MD.replace("- Run: do the task and report.", "Runs the task.")
        agent = replace(snapshot.agents[0], definition=TextFile("agents/worker/worker.md", text))
        self.assertIn('no mode run: list it in Responsibilities as "- Run: …"',
                      messages(check_agents(replace(snapshot, agents=(agent,)))))


class BotAndRosterRules(unittest.TestCase):
    def test_sections_out_of_order(self):
        snapshot = valid_snapshot()
        soul = TextFile("bots/umbrella/SOUL.md", SOUL_MD.replace("## Peer\n", "## Peers\n"))
        found = messages(check_souls(replace(snapshot, bots=(replace(snapshot.bots[0], soul=soul),))))
        self.assertTrue(found and found[0].startswith("sections must be"))

    def test_roster_does_not_match_the_folders(self):
        snapshot = replace(valid_snapshot(), claude_md=TextFile("CLAUDE.md", CLAUDE_MD.replace("alpha", "alpha, ghost")))
        self.assertTrue(messages(check_roster(snapshot))[0].startswith("Skills roster lists"))


class DiagramRules(unittest.TestCase):
    def test_source_without_an_export(self):
        snapshot = valid_snapshot()
        diagrams = {"alpha": replace(snapshot.diagrams["alpha"], exports=())}
        self.assertIn("no exported .svg next to this diagram source",
                      messages(check_diagrams(replace(snapshot, diagrams=diagrams))))

    def test_diagram_naming_a_missing_file(self):
        snapshot = valid_snapshot()
        source = TextFile("docs/skills/alpha/main.json", '{"tag": "gone.md"}')
        diagrams = {"alpha": replace(snapshot.diagrams["alpha"], sources={"main": source})}
        self.assertIn("names gone.md, which is not in skills/alpha",
                      messages(check_diagrams(replace(snapshot, diagrams=diagrams))))

    def test_skill_changed_without_its_diagram_warns(self):
        snapshot = replace(valid_snapshot(), changes=ChangeSet("main", ("skills/alpha/SKILL.md",)))
        findings = list(check_diagram_changes(snapshot))
        self.assertEqual([f.severity for f in findings], [Severity.WARNING])


class WorkContentRule(unittest.TestCase):
    def test_a_hit_fails_without_printing_the_term(self):
        files = (TextFile("bots/umbrella/retro-log.md", "talk to acme-internal\n"),)
        snapshot = replace(valid_snapshot(), tracked_text_files=files,
                           deny_list=DenyList(terms=("acme-internal",), configured=True))
        findings = list(check_work_content(snapshot))
        self.assertEqual(len(findings), 1)
        self.assertNotIn("acme-internal", findings[0].render())


    def test_a_term_in_a_diagram_counts_but_embedded_data_does_not(self):
        diagram = TextFile("docs/skills/alpha/main.svg",
                           "<style>src: url(data:font/woff2;base64,xxACMEyy==)</style>\n<text>Acme</text>\n")
        snapshot = replace(valid_snapshot(), tracked_text_files=(diagram,), deny_list=DenyList(("acme",), True))
        self.assertEqual([(f.path, f.line) for f in check_work_content(snapshot)], [("docs/skills/alpha/main.svg", 2)])


class WorkHomeRule(unittest.TestCase):
    MEMORY_LINE = AGENT_MD.split("\n").index(f"All memory lives in {HOME_PLACEHOLDER}/agent-memory/worker/.") + 1

    def test_memory_path_with_a_literal_home_folder(self):
        findings = self.findings_for_agent_memory_written_as("/Users/someone/.claude-work")
        self.assertEqual([(f.path, f.line) for f in findings], [("agents/worker/worker.md", self.MEMORY_LINE)])

    def test_memory_path_with_a_mistyped_placeholder(self):
        findings = self.findings_for_agent_memory_written_as("{{CLAUDE_WROK_HOME}}")
        self.assertEqual([(f.path, f.line) for f in findings], [("agents/worker/worker.md", self.MEMORY_LINE)])

    def test_placeholder_in_a_file_installed_unrendered(self):
        shared = TextFile("bots/_shared/collaboration.md", f"See {HOME_PLACEHOLDER}/CLAUDE.md.\n")
        findings = list(check_work_home_paths(replace(valid_snapshot(), tracked_text_files=(shared,))))
        self.assertEqual([(f.path, f.line) for f in findings], [("bots/_shared/collaboration.md", 1)])

    def test_home_folder_in_a_file_installed_unrendered(self):
        shared = TextFile("bots/_shared/collaboration.md", "Run with CLAUDE_CONFIG_DIR=/Users/First Last/.claude-work\n")
        findings = list(check_work_home_paths(replace(valid_snapshot(), tracked_text_files=(shared,))))
        self.assertEqual([(f.path, f.line) for f in findings], [("bots/_shared/collaboration.md", 1)])

    def findings_for_agent_memory_written_as(self, home):
        text = AGENT_MD.replace(f"{HOME_PLACEHOLDER}/agent-memory", f"{home}/agent-memory")
        agent = replace(valid_snapshot().agents[0], definition=TextFile("agents/worker/worker.md", text))
        return list(check_work_home_paths(replace(valid_snapshot(), agents=(agent,))))


class Service(unittest.TestCase):
    def test_runs_rules_on_the_snapshot_from_the_ports(self):
        class Repository:
            def snapshot(self):
                return valid_snapshot()

        class Changes:
            def changed_since(self, base):
                return ChangeSet(base, ("skills/alpha/SKILL.md",))

        class Deny:
            def load(self):
                return DenyList(terms=("never-present",), configured=True)

        result = CheckService(Repository(), Changes(), Deny()).run("main")
        self.assertTrue(result.passed)
        self.assertEqual(len(result.warnings), 1)
        self.assertEqual((result.skills, result.agents, result.bots), (1, 1, 1))


if __name__ == "__main__":
    unittest.main()
