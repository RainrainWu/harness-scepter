"""Tests for the adapters and the command lines, on temporary folders and git repositories."""

import io
import os
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from harness_check import cli
from harness_check.adapters.deny_list import EnvironmentDenyList
from harness_check.adapters.filesystem import FilesystemRepository
from harness_check.adapters.git import GitError, GitRepository


def git(root: Path, *arguments: str) -> None:
    subprocess.run(["git", "-C", str(root), *arguments], check=True, capture_output=True)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def minimal_repository(root: Path) -> None:
    """The smallest tree both command lines can read: the folders they walk, the README and CLAUDE.md."""
    for folder in ("skills", "agents", "bots", "profile"):
        (root / folder).mkdir(parents=True, exist_ok=True)
    write(root / "README.md", "")
    write(root / "CLAUDE.md", "## Roster\n- Bots (created):\n- Skills (created):\n- Sub-agents (created):\n")
    write(root / "profile" / "CLAUDE.md", "")


class Temporary(unittest.TestCase):
    def setUp(self) -> None:
        self._temporary = tempfile.TemporaryDirectory()
        self.base = Path(self._temporary.name).resolve()

    def tearDown(self) -> None:
        self._temporary.cleanup()


class Git(Temporary):
    def test_lists_names_with_spaces_and_non_ascii_letters_exactly(self) -> None:
        for name in ("plain.md", "my notes.md", "café.md"):
            write(self.base / name, "text\n")
        git(self.base, "init", "-q")
        git(self.base, "add", ".")
        self.assertEqual(sorted(GitRepository(self.base).tracked_paths()), ["café.md", "my notes.md", "plain.md"])

    def test_a_failure_is_raised_not_read_as_no_files(self) -> None:
        with self.assertRaisesRegex(GitError, "git ls-files failed"):
            GitRepository(self.base).tracked_paths()

    def test_a_base_is_never_read_as_an_option(self) -> None:
        git(self.base, "init", "-q")
        changes = GitRepository(self.base).changed_since(f"--output={self.base / 'written'}")
        self.assertIsNotNone(changes.error)
        self.assertFalse((self.base / "written").exists())


class Filesystem(Temporary):
    def test_scans_every_tracked_text_file_and_skips_binary_ones(self) -> None:
        minimal_repository(self.base)
        write(self.base / "docs" / "main.svg", "<svg/>\n")
        write(self.base / ".github" / "CODEOWNERS", "* @owner\n")
        (self.base / "image.png").write_bytes(b"\x89PNG\xff\xfe")
        tracked = ["docs/main.svg", ".github/CODEOWNERS", "image.png", "README.md"]
        snapshot = FilesystemRepository(self.base, lambda: tracked).snapshot()
        self.assertEqual([file.path for file in snapshot.tracked_text_files],
                         ["docs/main.svg", ".github/CODEOWNERS", "README.md"])

    def test_lists_every_file_in_an_agent_folder(self) -> None:
        minimal_repository(self.base)
        write(self.base / "agents" / "worker" / "worker.md", "")
        write(self.base / "agents" / "worker" / "references" / "notes.txt", "notes\n")
        (self.base / "agents" / "worker" / "assets").mkdir()
        (self.base / "agents" / "worker" / "assets" / "logo.png").write_bytes(b"\xff\xfe")
        agent = FilesystemRepository(self.base, lambda: ()).snapshot().agents[0]
        self.assertEqual(list(agent.references), ["notes.txt"])
        self.assertEqual(agent.assets, {"logo.png": None})


class DenyListFile(Temporary):
    def test_reads_terms_and_skips_comments(self) -> None:
        write(self.base / "terms.txt", "# a comment\nacme\n\n  globex  \n")
        deny_list = EnvironmentDenyList({"HARNESS_DENY_LIST": str(self.base / "terms.txt")}, self.base / "repo").load()
        self.assertEqual(deny_list.terms, ("acme", "globex"))

    def test_refuses_a_list_inside_the_repository(self) -> None:
        write(self.base / "terms.txt", "acme\n")
        deny_list = EnvironmentDenyList({"HARNESS_DENY_LIST": str(self.base / "terms.txt")}, self.base).load()
        self.assertEqual(deny_list.error, "the deny list must live outside this repository")


class CommandLines(Temporary):
    def run_quietly(self, command: object, *arguments: object, **options: object) -> int:
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return command(*arguments, **options)  # type: ignore[operator, no-any-return]

    def test_check_fails_when_git_cannot_list_the_files(self) -> None:
        minimal_repository(self.base)
        self.assertEqual(self.run_quietly(cli.main, [], root=self.base), 1)

    def test_install_expands_the_home_folder_in_the_work_home(self) -> None:
        repository, home = self.base / "repository", self.base / "home"
        minimal_repository(repository)
        with mock.patch.dict(os.environ, {"HOME": str(home)}):
            status = self.run_quietly(cli.install, ["--work-home=~/work"], root=repository)
        self.assertEqual(status, 0)
        self.assertTrue((home / "work" / "agents").is_dir())

    def test_install_exits_1_and_writes_nothing_on_a_refusal(self) -> None:
        repository, work = self.base / "repository", self.base / "work"
        minimal_repository(repository)
        write(work / "CLAUDE.md", "the user's own profile")
        self.assertEqual(self.run_quietly(cli.install, ["--work-home", str(work)], root=repository), 1)
        self.assertEqual(sorted(path.name for path in work.iterdir()), ["CLAUDE.md"])


if __name__ == "__main__":
    unittest.main()
