"""Reads harness-scepter from disk into a RepositorySnapshot."""

from pathlib import Path
from typing import Callable, Dict, Iterable, Optional

from harness_check.domain.model import (AgentFolder, BotFolder, DiagramFolder, RepositorySnapshot,
                                        SkillFolder, TextFile)

SCANNED_SUFFIXES = {".md", ".json", ".py", ".sh", ".yml", ".yaml", ".txt"}


class FilesystemRepository:
    """Implements RepositorySource. tracked_paths lists the files git tracks, for the work-content scan."""

    def __init__(self, root: Path, tracked_paths: Callable[[], Iterable[str]]):
        self._root = root
        self._tracked_paths = tracked_paths

    def snapshot(self) -> RepositorySnapshot:
        return RepositorySnapshot(
            skills=tuple(self._skill(name) for name in self._folders("skills")),
            agents=tuple(self._agent(name) for name in self._folders("agents")),
            bots=tuple(self._bot(name) for name in self._folders("bots")),
            diagrams={name: self._diagrams(name) for name in self._folders("skills")},
            readme=self._text("README.md"),
            claude_md=self._text("CLAUDE.md"),
            top_level_entries=tuple(sorted(p.name for p in self._root.iterdir())),
            tracked_text_files=tuple(self._text(path) for path in self._tracked_paths()
                                     if Path(path).suffix in SCANNED_SUFFIXES and (self._root / path).is_file()),
        )

    def _folders(self, directory: str):
        return sorted(p.name for p in (self._root / directory).iterdir() if p.is_dir() and not p.name.startswith("_"))

    def _text(self, relative: str) -> TextFile:
        return TextFile(relative, (self._root / relative).read_text(encoding="utf-8"))

    def _optional_text(self, relative: str) -> Optional[TextFile]:
        return self._text(relative) if (self._root / relative).is_file() else None

    def _markdown_in(self, relative: str) -> Dict[str, TextFile]:
        folder = self._root / relative
        return {p.name: self._text(f"{relative}/{p.name}") for p in sorted(folder.glob("*.md"))} if folder.is_dir() else {}

    def _skill(self, name: str) -> SkillFolder:
        base = f"skills/{name}"
        references = {p.name: self._text(f"{base}/references/{p.name}")
                      for p in sorted((self._root / base / "references").glob("*")) if p.is_file()}
        assets = {p.name: (self._text(f"{base}/assets/{p.name}") if p.suffix in (".md", ".json") else None)
                  for p in sorted((self._root / base / "assets").glob("*")) if p.is_file()}
        return SkillFolder(name, self._optional_text(f"{base}/SKILL.md"), references, assets)

    def _agent(self, name: str) -> AgentFolder:
        base = f"agents/{name}"
        assets = {p.name: (self._text(f"{base}/assets/{p.name}") if p.suffix == ".json" else None)
                  for p in sorted((self._root / base / "assets").glob("*")) if p.is_file()}
        return AgentFolder(name, self._optional_text(f"{base}/{name}.md"), self._markdown_in(f"{base}/references"), assets)

    def _bot(self, name: str) -> BotFolder:
        base = self._root / "bots" / name
        return BotFolder(name, self._optional_text(f"bots/{name}/SOUL.md"),
                         tuple(sorted(p.name for p in base.iterdir() if p.is_file())))

    def _diagrams(self, skill: str) -> DiagramFolder:
        base = f"docs/skills/{skill}"
        folder = self._root / base
        if not folder.is_dir():
            return DiagramFolder(skill)
        return DiagramFolder(skill,
                             {p.stem: self._text(f"{base}/{p.name}") for p in sorted(folder.glob("*.json"))},
                             tuple(sorted(p.stem for p in folder.glob("*.svg"))))
