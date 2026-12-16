"""Tests for the installer: the plan on in-memory state, and the work home adapter on a temporary folder."""

import os
import tempfile
import unittest
from unittest import mock
from dataclasses import replace
from pathlib import Path

from harness_check.adapters.work_home import FilesystemWorkHome
from harness_check.application.installation import (LEGACY_MARKER, MARKER, InstallService, inspected_paths,
                                                    plan_installation)
from harness_check.domain.installation import Entry, WorkHomeState
from harness_check.domain.model import AgentFolder, TextFile
from harness_check.rules.policy import HOME_PLACEHOLDER
from tests.test_rules import valid_snapshot

REPOSITORY = "/repository"
WORK_HOME = "/work & home"
FOLDER = Entry(exists=True, is_directory=True)
FILE = Entry(exists=True)
SYMLINK = Entry(exists=True, is_symlink=True, symlink_target="/repository/agents")
FOREIGN_SYMLINK = Entry(exists=True, is_symlink=True, symlink_target="/elsewhere/agents")


def state(entries=None, managed=()):
    return WorkHomeState(WORK_HOME, entries or {}, tuple(managed))


class Plan(unittest.TestCase):
    def test_a_fresh_install_links_and_renders(self):
        plan = plan_installation(valid_snapshot(), state(), REPOSITORY)
        self.assertTrue(plan.allowed)
        self.assertEqual([(link.link, link.target) for link in plan.links],
                         [("CLAUDE.md", "/repository/profile/CLAUDE.md"), ("skills", "/repository/skills")])
        agent = plan.agents[0]
        self.assertNotIn(HOME_PLACEHOLDER, agent.definition)
        self.assertIn(f"{WORK_HOME}/agent-memory/worker/", agent.definition, "a path is copied as written, & included")
        self.assertEqual([link.target for link in agent.folders],
                         ["/repository/agents/worker/references", "/repository/agents/worker/assets"])

    def test_refuses_real_files_and_an_agents_folder_it_did_not_create(self):
        plan = plan_installation(valid_snapshot(), state({"CLAUDE.md": FILE, "agents": FOLDER}), REPOSITORY)
        self.assertFalse(plan.allowed)
        self.assertEqual(len(plan.problems), 2)

    def test_never_replaces_a_users_own_agent_of_the_same_name(self):
        entries = {"agents": FOLDER, f"agents/{MARKER}": FILE, "agents/worker.md": FILE}
        plan = plan_installation(valid_snapshot(), state(entries, managed=["other"]), REPOSITORY)
        self.assertIn("agents/worker.md was not installed by this installer", plan.problems[0])

    def test_replaces_only_the_agents_it_installed(self):
        entries = {"agents": FOLDER, f"agents/{LEGACY_MARKER}": FILE, "agents/worker": FOLDER}
        plan = plan_installation(valid_snapshot(), state(entries, managed=["worker", "../escape", ".hidden"]),
                                 REPOSITORY)
        self.assertTrue(plan.allowed)
        self.assertEqual(plan.remove_agents, ("worker",))

    def test_replaces_the_agents_symlink_of_earlier_versions(self):
        plan = plan_installation(valid_snapshot(), state({"agents": SYMLINK}), REPOSITORY)
        self.assertTrue(plan.allowed and plan.replace_agents_symlink)

    def test_refuses_a_symlink_that_leads_outside_the_repository(self):
        plan = plan_installation(valid_snapshot(), state({"agents": FOREIGN_SYMLINK, "skills": FOREIGN_SYMLINK}),
                                 REPOSITORY)
        self.assertEqual(len(plan.problems), 2)
        self.assertIn("links outside this repository", plan.problems[0])

    def test_warns_about_a_missing_link_target(self):
        missing = WorkHomeState(WORK_HOME, missing_targets=("/repository/skills",))
        plan = plan_installation(valid_snapshot(), missing, REPOSITORY)
        self.assertTrue(plan.allowed)
        self.assertEqual(plan.warnings, ("/repository/skills does not exist yet; the link will resolve once it does",))

    def test_skips_an_agent_without_a_definition(self):
        snapshot = valid_snapshot()
        snapshot = replace(snapshot, agents=(AgentFolder("empty", None),))
        plan = plan_installation(snapshot, state(), REPOSITORY)
        self.assertEqual(plan.agents, ())
        self.assertIn("which has no empty.md", plan.warnings[0])


class StaticRepository:
    def __init__(self, snapshot):
        self._snapshot = snapshot

    def snapshot(self):
        return self._snapshot


class WorkHomeOnDisk(unittest.TestCase):
    def setUp(self):
        self._temporary = tempfile.TemporaryDirectory()
        self.base = Path(self._temporary.name)
        self.repository = self.base / "repository"
        for folder in ("profile", "skills", "agents/worker/references", "agents/worker/assets"):
            (self.repository / folder).mkdir(parents=True)
        self.work_home = self.base / "work"

    def tearDown(self):
        self._temporary.cleanup()

    def install(self):
        service = InstallService(StaticRepository(valid_snapshot()), FilesystemWorkHome(self.work_home),
                                 str(self.repository))
        return service.run()

    def test_installs_and_reinstalls(self):
        for _ in range(2):
            self.assertTrue(self.install().allowed)
        agents = self.work_home / "agents"
        self.assertEqual((agents / MARKER).read_text(), "worker\n")
        self.assertTrue((self.work_home / "skills").is_symlink())
        self.assertTrue((agents / "worker" / "references").is_symlink())
        rendered = (agents / "worker" / "worker.md").read_text()
        self.assertIn(f"{self.work_home}/agent-memory/worker/", rendered)
        self.assertEqual([p.name for p in self.work_home.iterdir() if p.name.startswith(".")], [],
                         "no staging folder or temporary link is left behind")

    def test_takes_over_a_shell_install_and_keeps_other_agents(self):
        agents = self.work_home / "agents"
        (agents / "worker").mkdir(parents=True)
        (agents / "worker" / "stale.md").write_text("old")
        (agents / "mine.md").write_text("the user's own agent")
        (agents / LEGACY_MARKER).write_text("worker\n")
        self.assertTrue(self.install().allowed)
        self.assertFalse((agents / "worker" / "stale.md").exists())
        self.assertTrue((agents / "mine.md").exists())
        self.assertFalse((agents / LEGACY_MARKER).exists())
        self.assertEqual((agents / MARKER).read_text(), "worker\n")

    def test_a_refusal_writes_nothing(self):
        (self.work_home / "agents").mkdir(parents=True)
        (self.work_home / "agents" / "worker.md").write_text("the user's own agent")
        self.assertFalse(self.install().allowed)
        self.assertEqual(sorted(p.name for p in self.work_home.rglob("*")), ["agents", "worker.md"])

    def test_replaces_an_earlier_agents_symlink_and_drops_removed_agents(self):
        self.work_home.mkdir()
        (self.work_home / "agents").symlink_to(self.repository / "agents")
        self.assertTrue(self.install().allowed)
        agents = self.work_home / "agents"
        self.assertFalse(agents.is_symlink())
        (agents / "dropped").mkdir()
        (agents / MARKER).write_text("worker\ndropped\n")
        self.assertTrue(self.install().allowed)
        self.assertFalse((agents / "dropped").exists())
        self.assertTrue((self.repository / "agents" / "worker").is_dir(), "the repository is never touched")

    def test_refuses_a_symlink_the_user_made(self):
        mine = self.base / "mine"
        mine.mkdir()
        self.work_home.mkdir()
        (self.work_home / "agents").symlink_to(mine)
        self.assertFalse(self.install().allowed)
        self.assertEqual(os.readlink(self.work_home / "agents"), str(mine))

    def test_a_failed_render_leaves_the_installed_agents_as_they_were(self):
        self.assertTrue(self.install().allowed)
        installed = (self.work_home / "agents" / "worker" / "worker.md").read_text()
        write_text = Path.write_text

        def fail_in_staging(path: Path, *arguments: object, **options: object) -> int:
            if ".agents-staging" in str(path):
                raise OSError("disk full")
            return write_text(path, *arguments, **options)  # type: ignore[arg-type]

        with mock.patch.object(Path, "write_text", fail_in_staging):
            with self.assertRaisesRegex(OSError, "disk full"):
                self.install()
        self.assertEqual((self.work_home / "agents" / "worker" / "worker.md").read_text(), installed)
        self.assertEqual([p.name for p in self.work_home.iterdir() if p.name.startswith(".agents-staging")], [])

    def test_inspects_what_the_plan_asks_about(self):
        paths = inspected_paths(valid_snapshot())
        self.assertIn("agents/worker.md", paths)
        state_on_disk = FilesystemWorkHome(self.work_home).inspect(paths, [str(self.base / "missing")])
        self.assertEqual(state_on_disk.missing_targets, (str(self.base / "missing"),))
        self.assertFalse(state_on_disk.entry("agents").exists)


if __name__ == "__main__":
    unittest.main()
