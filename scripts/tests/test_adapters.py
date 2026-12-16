"""Tests for the adapters and the command lines, on temporary folders and git repositories."""

import subprocess
import sys
from pathlib import Path

import pytest

from harness.adapters.deny_list import EnvironmentDenyList
from harness.adapters.filesystem import FilesystemRepository
from harness.adapters.git import GitError, GitRepository
from harness.entrypoints import check, install
from harness.entities.model import DenyListTerms, DenyListUnusable

SCRIPTS = Path(__file__).resolve().parents[1]


def git(root: Path, *arguments: str) -> None:
    subprocess.run(["git", "-C", str(root), *arguments], check=True, capture_output=True)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def minimal_repository(root: Path) -> Path:
    """The smallest tree both command lines can read: the folders they walk, the README and CLAUDE.md."""
    for folder in ("skills", "agents", "bots", "profile"):
        (root / folder).mkdir(parents=True, exist_ok=True)
    write(root / "README.md", "")
    write(root / "CLAUDE.md", "## Roster\n- Bots (created):\n- Skills (created):\n- Sub-agents (created):\n")
    write(root / "profile" / "CLAUDE.md", "")
    return root


class TestGit:
    def test_lists_names_with_spaces_and_non_ascii_letters_exactly(self, base):
        for name in ("plain.md", "my notes.md", "café.md"):
            write(base / name, "text\n")
        git(base, "init", "-q")
        git(base, "add", ".")
        assert sorted(GitRepository(base).tracked_paths()) == ["café.md", "my notes.md", "plain.md"]

    def test_a_failure_is_raised_not_read_as_no_files(self, base):
        with pytest.raises(GitError, match="git ls-files failed"):
            GitRepository(base).tracked_paths()

    def test_a_base_is_never_read_as_an_option(self, base):
        git(base, "init", "-q")
        changes = GitRepository(base).changed_since(f"--output={base / 'written'}")
        assert changes.error is not None
        assert not (base / "written").exists()


class TestFilesystem:
    def test_scans_every_tracked_text_file_and_skips_binary_ones(self, base):
        minimal_repository(base)
        write(base / "docs" / "main.svg", "<svg/>\n")
        write(base / ".github" / "CODEOWNERS", "* @owner\n")
        (base / "image.png").write_bytes(b"\x89PNG\xff\xfe")
        tracked = ["docs/main.svg", ".github/CODEOWNERS", "image.png", "README.md"]
        snapshot = FilesystemRepository(base, lambda: tracked).snapshot()
        assert [file.path for file in snapshot.tracked_text_files] == ["docs/main.svg", ".github/CODEOWNERS", "README.md"]

    def test_lists_every_file_in_an_agent_folder(self, base):
        minimal_repository(base)
        write(base / "agents" / "worker" / "worker.md", "")
        write(base / "agents" / "worker" / "references" / "notes.txt", "notes\n")
        (base / "agents" / "worker" / "assets").mkdir()
        (base / "agents" / "worker" / "assets" / "logo.png").write_bytes(b"\xff\xfe")
        agent = FilesystemRepository(base, lambda: ()).snapshot().agents[0]
        assert list(agent.references) == ["notes.txt"]
        assert agent.assets == {"logo.png": None}

    def test_reads_every_diagram_folder_with_or_without_a_skill(self, base):
        minimal_repository(base)
        (base / "skills" / "alpha").mkdir()
        write(base / "docs" / "skills" / "gone" / "main.json", "{}")
        write(base / "docs" / "skills" / "README.md", "")
        assert sorted(FilesystemRepository(base, lambda: ()).snapshot().diagrams) == ["gone"]


class TestDenyListFile:
    def test_reads_terms_and_skips_comments(self, base):
        write(base / "terms.txt", "# a comment\nacme\n\n  globex  \n")
        loaded = EnvironmentDenyList({"HARNESS_DENY_LIST": str(base / "terms.txt")}, base / "repo").load()
        assert loaded == DenyListTerms(("acme", "globex"))

    def test_refuses_a_list_inside_the_repository(self, base):
        write(base / "terms.txt", "acme\n")
        loaded = EnvironmentDenyList({"HARNESS_DENY_LIST": str(base / "terms.txt")}, base).load()
        assert loaded == DenyListUnusable("the deny list must live outside this repository")


class TestCommandLines:
    def test_check_fails_when_git_cannot_list_the_files(self, base, capsys):
        assert check.main([], root=minimal_repository(base)) == 1
        assert "git ls-files failed" in capsys.readouterr().err

    def test_check_fails_when_a_required_deny_list_is_not_set(self, base, monkeypatch, capsys):
        repository = minimal_repository(base)
        git(repository, "init", "-q")
        monkeypatch.delenv("HARNESS_DENY_LIST", raising=False)
        assert check.main([], root=repository) == 0
        assert check.main(["--require-deny-list"], root=repository) == 1
        assert "the deny list is required" in capsys.readouterr().out

    def test_install_expands_the_home_folder_in_the_work_home(self, base, monkeypatch):
        repository, home = minimal_repository(base / "repository"), base / "home"
        monkeypatch.setenv("HOME", str(home))
        assert install.main(["--work-home=~/work"], root=repository) == 0
        assert (home / "work" / "agents").is_dir()

    def test_install_exits_1_and_writes_nothing_on_a_refusal(self, base):
        repository, work = minimal_repository(base / "repository"), base / "work"
        write(work / "CLAUDE.md", "the user's own profile")
        assert install.main(["--work-home", str(work)], root=repository) == 1
        assert sorted(path.name for path in work.iterdir()) == ["CLAUDE.md"]

    def test_install_imports_only_the_standard_library(self):
        """A host runs install.py with plain python3, so it must not need the checker's dependencies."""
        probe = ("import sys, harness.entrypoints.install; "
                 "print(sorted(name for name in ('yaml', 'markdown_it', 'jsonschema') if name in sys.modules))")
        output = subprocess.run([sys.executable, "-c", probe], cwd=SCRIPTS, capture_output=True, text=True, check=True)
        assert output.stdout.strip() == "[]"
