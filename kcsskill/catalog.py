"""Read Skill metadata without importing or executing third-party files."""
import re
from pathlib import Path
from typing import Iterable

from .models import Skill

MAX_SKILL_FILE_BYTES = 1024 * 1024


def _frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end < 0:
        return {}
    values: dict[str, str] = {}
    for line in text[3:end].splitlines():
        match = re.match(r"^\s*(name|description)\s*:\s*(.*?)\s*$", line, re.I)
        if match:
            values[match.group(1).lower()] = match.group(2).strip(" '\"")
    return values


def scan_roots(roots: Iterable[Path]) -> list[Skill]:
    found: dict[str, Skill] = {}
    for root in roots:
        root = root.expanduser()
        if not root.is_dir():
            continue
        try:
            for file in root.rglob("SKILL.md"):
                try:
                    if file.is_symlink() or file.stat().st_size > MAX_SKILL_FILE_BYTES:
                        continue
                    text = file.read_text(encoding="utf-8", errors="replace")
                except OSError:
                    continue
                meta = _frontmatter(text)
                rel = str(file.resolve())
                skill = Skill(id=f"local:{rel.lower()}", name=meta.get("name") or file.parent.name,
                              description=meta.get("description", ""), path=rel,
                              compatibility="Codex 目录已发现；实际运行未验证")
                found[rel.lower()] = skill
        except OSError:
            continue
    return sorted(found.values(), key=lambda s: s.name.casefold())


def codex_roots(project_root: Path | None = None) -> list[Path]:
    project = (project_root or Path.cwd()).resolve()
    return [Path.home() / ".codex" / "skills", project / ".agents" / "skills"]
