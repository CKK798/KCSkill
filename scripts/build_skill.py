"""Create a self-contained Codex Skill distribution from the canonical engine."""
import argparse
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=ROOT / "dist" / "kcsskill")
    out = parser.parse_args().out.resolve()
    default_output = (ROOT / "dist" / "kcsskill").resolve()
    if out == ROOT or (ROOT in out.parents and out != default_output):
        raise SystemExit("Output must be dist/kcsskill or outside the repository.")
    if out.exists():
        raise SystemExit(f"Output already exists: {out}; clear the generated output before rebuilding.")
    out.mkdir(parents=True)
    shutil.copy2(ROOT / "skills" / "kcsskill" / "SKILL.md", out / "SKILL.md")
    shutil.copytree(ROOT / "kcsskill", out / "scripts" / "kcsskill",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    (out / "scripts" / "kcsskill.py").write_text(
        "from kcsskill.cli import main\nraise SystemExit(main())\n", encoding="utf-8")
    print(f"Skill package created at {out}")


if __name__ == "__main__":
    main()
