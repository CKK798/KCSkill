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


def scan_roots(roots: Iterable[Path | tuple[Path, str]]) -> list[Skill]:
    found: dict[str, Skill] = {}
    for entry in roots:
        root, agent = entry if isinstance(entry, tuple) else (entry, "通用 Agent Skills")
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
                current = found.get(rel.lower())
                agents = tuple(dict.fromkeys((*((current.agents) if current else ()), agent)))
                found[rel.lower()] = Skill(
                    id=f"local:{rel.lower()}", name=meta.get("name") or file.parent.name,
                    description=meta.get("description", ""), path=rel,
                    compatibility=f"已在 {', '.join(agents)} 目录发现；Agent 实际调用未验证",
                    agents=agents,
                )
        except OSError:
            continue
    return sorted(found.values(), key=lambda s: s.name.casefold())


AGENT_LABELS = {
    "standard": "通用 Agent Skills",
    "codex": "Codex",
    "claude": "Claude Code",
    "gemini": "Gemini CLI",
    "copilot": "VS Code / Copilot",
}


def discover_roots(project_root: Path | None = None, agent: str = "all") -> list[tuple[Path, str]]:
    project = (project_root or Path.cwd()).resolve()
    home = Path.home()
    layouts = {
        "standard": [(home / ".agents" / "skills", "global"), (project / ".agents" / "skills", "project")],
        "codex": [(home / ".codex" / "skills", "global"), (home / ".agents" / "skills", "global"),
                  (project / ".agents" / "skills", "project"), (project / ".github" / "skills", "project")],
        "claude": [(home / ".claude" / "skills", "global"), (project / ".claude" / "skills", "project")],
        "gemini": [(home / ".gemini" / "skills", "global"), (project / ".gemini" / "skills", "project")],
        "copilot": [(home / ".copilot" / "skills", "global"), (project / ".github" / "skills", "project"),
                    (project / ".claude" / "skills", "project")],
    }
    selected = list(AGENT_LABELS) if agent == "all" else [agent]
    roots: list[tuple[Path, str]] = []
    for key in selected:
        for path, scope in layouts[key]:
            roots.append((path, f"{AGENT_LABELS[key]}·{'个人' if scope == 'global' else '项目'}"))
    return roots


def codex_roots(project_root: Path | None = None) -> list[Path]:
    """Backward-compatible Codex root helper."""
    return [path for path, _label in discover_roots(project_root, "codex")]
