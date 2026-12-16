"""Reads harness-scepter from disk into a RepositorySnapshot."""

from collections.abc import Callable, Iterable, Iterator
from pathlib import Path

from harness.entities.files import FolderFiles, TextFile
from harness.entities.model import AgentFolder, BotFolder, DiagramFolder, RepositorySnapshot, SkillFolder


class FilesystemRepository:
    """Implements RepositorySource. tracked_paths lists the files git tracks, for the work-content scan."""

    def __init__(self, root: Path, tracked_paths: Callable[[], Iterable[str]]) -> None:
        self._root = root
        self._tracked_paths = tracked_paths

    def snapshot(self) -> RepositorySnapshot:
        return RepositorySnapshot(
            skills=tuple(self._skill(name) for name in self._folders("skills")),
            agents=tuple(self._agent(name) for name in self._folders("agents")),
            bots=tuple(self._bot(name) for name in self._folders("bots")),
            diagrams={name: self._diagrams(name) for name in self._folders("docs/skills")},
            readme=self._text("README.md"),
            claude_md=self._text("CLAUDE.md"),
            top_level_entries=tuple(sorted(entry.name for entry in self._root.iterdir())),
            tracked_text_files=tuple(self._tracked_text_files()),
        )

    def _tracked_text_files(self) -> Iterator[TextFile]:
        """Every tracked file that reads as UTF-8 text, whatever its suffix; binary files are skipped."""
        for path in self._tracked_paths():
            if (self._root / path).is_file():
                file = self._decoded(path)
                if file is not None:
                    yield file

    def _folders(self, directory: str) -> list[str]:
        folder = self._root / directory
        if not folder.is_dir():
            return []
        return sorted(entry.name for entry in folder.iterdir() if entry.is_dir() and not entry.name.startswith("_"))

    def _text(self, relative: str) -> TextFile:
        return TextFile(path=relative, text=(self._root / relative).read_text(encoding="utf-8"))

    def _optional_text(self, relative: str) -> TextFile | None:
        return self._text(relative) if (self._root / relative).is_file() else None

    def _decoded(self, relative: str) -> TextFile | None:
        try:
            return self._text(relative)
        except UnicodeDecodeError:
            return None

    def _files_in(self, relative: str) -> FolderFiles:
        """Every file in a folder by name, so the rules see each one; None for a file that is not UTF-8 text."""
        folder = self._root / relative
        if not folder.is_dir():
            return {}
        return {
            entry.name: self._decoded(f"{relative}/{entry.name}")
            for entry in sorted(folder.iterdir())
            if entry.is_file()
        }

    def _skill(self, name: str) -> SkillFolder:
        base = f"skills/{name}"
        return SkillFolder(
            name=name,
            skill_md=self._optional_text(f"{base}/SKILL.md"),
            references=self._files_in(f"{base}/references"),
            assets=self._files_in(f"{base}/assets"),
        )

    def _agent(self, name: str) -> AgentFolder:
        base = f"agents/{name}"
        return AgentFolder(
            name=name,
            definition=self._optional_text(f"{base}/{name}.md"),
            references=self._files_in(f"{base}/references"),
            assets=self._files_in(f"{base}/assets"),
        )

    def _bot(self, name: str) -> BotFolder:
        base = self._root / "bots" / name
        return BotFolder(
            name=name,
            soul=self._optional_text(f"bots/{name}/SOUL.md"),
            file_names=tuple(sorted(entry.name for entry in base.iterdir() if entry.is_file())),
        )

    def _diagrams(self, skill: str) -> DiagramFolder:
        base = f"docs/skills/{skill}"
        folder = self._root / base
        return DiagramFolder(
            skill=skill,
            sources={source.stem: self._text(f"{base}/{source.name}") for source in sorted(folder.glob("*.json"))},
            exports=tuple(sorted(export.stem for export in folder.glob("*.svg"))),
        )
