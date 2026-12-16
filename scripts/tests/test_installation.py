"""Tests for the installer: the plan on in-memory state, and the work home adapter on a temporary folder."""

import os
from pathlib import Path
from typing import Dict, Iterable, Optional

import pytest

from harness.adapters.work_home import LEGACY_MARKER, MARKER, FilesystemWorkHome
from harness.use_cases.install import InstallService, inspected_paths, plan_installation
from harness.entities.installation import Entry, Folder, InstallPlan, Missing, RegularFile, Symlink, WorkHomeState
from harness.entities.model import AgentFolder
from harness.entities.policy import HOME_PLACEHOLDER
from tests.samples import StaticRepository, valid_snapshot

REPOSITORY = "/repository"
WORK_HOME = "/work & home"
OWN_SYMLINK = Symlink(target="/repository/agents")
FOREIGN_SYMLINK = Symlink(target="/elsewhere/agents")


def state(entries: Optional[Dict[str, Entry]] = None, managed: Optional[Iterable[str]] = None) -> WorkHomeState:
    """The work home with these entries; managed lists the agents an earlier install put in its agents folder."""
    return WorkHomeState(root=WORK_HOME, entries=entries or {}, agents_managed=managed is not None,
                         managed_agents=tuple(managed or ()))


def plan(work_home: WorkHomeState) -> InstallPlan:
    return plan_installation(valid_snapshot(), work_home, REPOSITORY)


class TestPlan:
    def test_a_fresh_install_links_and_renders(self):
        fresh = plan(state())
        assert fresh.allowed
        assert [(link.link, link.target) for link in fresh.links] == [
            ("CLAUDE.md", "/repository/profile/CLAUDE.md"), ("skills", "/repository/skills")]
        agent = fresh.agents[0]
        assert HOME_PLACEHOLDER not in agent.definition
        assert f"{WORK_HOME}/agent-memory/worker/" in agent.definition, "a path is copied as written, & included"
        assert [link.target for link in agent.folders] == [
            "/repository/agents/worker/references", "/repository/agents/worker/assets"]

    def test_refuses_real_files_and_an_agents_folder_it_did_not_create(self):
        refused = plan(state({"CLAUDE.md": RegularFile(), "agents": Folder()}))
        assert not refused.allowed
        assert len(refused.problems) == 2

    def test_never_replaces_a_users_own_agent_of_the_same_name(self):
        refused = plan(state({"agents": Folder(), "agents/worker.md": RegularFile()}, managed=["other"]))
        assert "agents/worker.md was not installed by this installer" in refused.problems[0]

    def test_replaces_only_the_agents_it_installed(self):
        replaced = plan(state({"agents": Folder(), "agents/worker": Folder()}, managed=["worker", "../escape", ".hidden"]))
        assert replaced.allowed
        assert replaced.remove_agents == ("worker",)

    def test_replaces_the_agents_symlink_of_earlier_versions(self):
        replaced = plan(state({"agents": OWN_SYMLINK}))
        assert replaced.allowed and replaced.replace_agents_symlink

    def test_refuses_a_symlink_that_leads_outside_the_repository(self):
        refused = plan(state({"agents": FOREIGN_SYMLINK, "skills": FOREIGN_SYMLINK}))
        assert len(refused.problems) == 2
        assert "links outside this repository" in refused.problems[0]

    def test_warns_about_a_missing_link_target(self):
        warned = plan(WorkHomeState(root=WORK_HOME, missing_targets=("/repository/skills",)))
        assert warned.allowed
        assert warned.warnings == ("/repository/skills does not exist yet; the link will resolve once it does",)

    def test_skips_an_agent_without_a_definition(self):
        snapshot = valid_snapshot().replace(agents=(AgentFolder(name="empty", definition=None),))
        skipped = plan_installation(snapshot, state(), REPOSITORY)
        assert skipped.agents == ()
        assert "which has no empty.md" in skipped.warnings[0]


class Disk:
    """A repository with one agent, and a work home to install it into, on a temporary folder."""

    def __init__(self, base: Path):
        self.base = base
        self.repository = base / "repository"
        for folder in ("profile", "skills", "agents/worker/references", "agents/worker/assets"):
            (self.repository / folder).mkdir(parents=True)
        self.work_home = base / "work"
        self.agents = self.work_home / "agents"

    def install(self) -> InstallPlan:
        service = InstallService(StaticRepository(valid_snapshot()), FilesystemWorkHome(self.work_home),
                                 str(self.repository))
        return service.run()


@pytest.fixture
def disk(base: Path) -> Disk:
    return Disk(base)


class TestWorkHomeOnDisk:
    def test_installs_and_reinstalls(self, disk):
        for _ in range(2):
            assert disk.install().allowed
        assert (disk.agents / MARKER).read_text() == "worker\n"
        assert (disk.work_home / "skills").is_symlink()
        assert (disk.agents / "worker" / "references").is_symlink()
        assert f"{disk.work_home}/agent-memory/worker/" in (disk.agents / "worker" / "worker.md").read_text()
        assert [path.name for path in disk.work_home.iterdir() if path.name.startswith(".")] == [], \
            "no staging folder or temporary link is left behind"

    def test_takes_over_a_shell_install_and_keeps_other_agents(self, disk):
        (disk.agents / "worker").mkdir(parents=True)
        (disk.agents / "worker" / "stale.md").write_text("old")
        (disk.agents / "mine.md").write_text("the user's own agent")
        (disk.agents / LEGACY_MARKER).write_text("worker\n")
        assert disk.install().allowed
        assert not (disk.agents / "worker" / "stale.md").exists()
        assert (disk.agents / "mine.md").exists()
        assert not (disk.agents / LEGACY_MARKER).exists()
        assert (disk.agents / MARKER).read_text() == "worker\n"

    def test_a_refusal_writes_nothing(self, disk):
        disk.agents.mkdir(parents=True)
        (disk.agents / "worker.md").write_text("the user's own agent")
        assert not disk.install().allowed
        assert sorted(path.name for path in disk.work_home.rglob("*")) == ["agents", "worker.md"]

    def test_a_marker_in_a_symlinked_agents_folder_is_not_an_earlier_install(self, disk):
        mine = disk.base / "mine"
        mine.mkdir()
        (mine / MARKER).write_text("worker\n")
        disk.work_home.mkdir()
        disk.agents.symlink_to(mine)
        inspected = FilesystemWorkHome(disk.work_home).inspect(["agents"], [])
        assert not inspected.agents_managed and inspected.managed_agents == ()

    def test_replaces_an_earlier_agents_symlink_and_drops_removed_agents(self, disk):
        disk.work_home.mkdir()
        disk.agents.symlink_to(disk.repository / "agents")
        assert disk.install().allowed
        assert not disk.agents.is_symlink()
        (disk.agents / "dropped").mkdir()
        (disk.agents / MARKER).write_text("worker\ndropped\n")
        assert disk.install().allowed
        assert not (disk.agents / "dropped").exists()
        assert (disk.repository / "agents" / "worker").is_dir(), "the repository is never touched"

    def test_refuses_a_symlink_the_user_made(self, disk):
        mine = disk.base / "mine"
        mine.mkdir()
        disk.work_home.mkdir()
        disk.agents.symlink_to(mine)
        assert not disk.install().allowed
        assert os.readlink(disk.agents) == str(mine)

    def test_a_failed_render_leaves_the_installed_agents_as_they_were(self, disk, monkeypatch):
        assert disk.install().allowed
        installed = (disk.agents / "worker" / "worker.md").read_text()
        write_text = Path.write_text

        def fail_in_staging(path: Path, *arguments: object, **options: object) -> int:
            if ".agents-staging" in str(path):
                raise OSError("disk full")
            return write_text(path, *arguments, **options)  # type: ignore[arg-type]

        monkeypatch.setattr(Path, "write_text", fail_in_staging)
        with pytest.raises(OSError, match="disk full"):
            disk.install()
        monkeypatch.undo()
        assert (disk.agents / "worker" / "worker.md").read_text() == installed
        assert [path.name for path in disk.work_home.iterdir() if path.name.startswith(".agents-staging")] == []

    def test_inspects_what_the_plan_asks_about(self, disk):
        paths = inspected_paths(valid_snapshot())
        assert "agents/worker.md" in paths
        inspected = FilesystemWorkHome(disk.work_home).inspect(paths, [str(disk.base / "missing")])
        assert inspected.missing_targets == (str(disk.base / "missing"),)
        assert inspected.entry("agents") == Missing()
