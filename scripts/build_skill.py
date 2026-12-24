"""Create a self-contained Agent Skill distribution from the canonical engine."""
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
    marker = out / ".kcsskill-generated"
    if out.exists():
        if out != default_output or not marker.is_file() or marker.read_text(encoding="utf-8").strip() != "KCSkill generated output":
            raise SystemExit(f"Refusing to replace an unmarked output directory: {out}")
        shutil.rmtree(out)
    out.mkdir(parents=True)
    shutil.copy2(ROOT / "skills" / "kcsskill" / "SKILL.md", out / "SKILL.md")
    shutil.copytree(ROOT / "kcsskill", out / "scripts" / "kcsskill",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    (out / "scripts" / "kcsskill.py").write_text(
        "from kcsskill.cli import main\nraise SystemExit(main())\n", encoding="utf-8")
    marker.write_text("KCSkill generated output\n", encoding="utf-8")
    print(f"Skill package created at {out}")


if __name__ == "__main__":
    main()
