"""Package the generated self-contained Agent Skill directory into a ZIP."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "dist" / "kcsskill"
ARCHIVE = ROOT / "dist" / "KCSkill-Agent-Skill.zip"


def main() -> None:
    if not (SOURCE / "SKILL.md").is_file():
        raise SystemExit("Skill package is missing; run scripts/build_skill.py first.")
    with ZipFile(ARCHIVE, "w", compression=ZIP_DEFLATED) as bundle:
        for file in SOURCE.rglob("*"):
            if file.is_file() and "__pycache__" not in file.parts and file.name != ".kcsskill-generated":
                bundle.write(file, file.relative_to(SOURCE))
    print(f"Agent Skill package created: {ARCHIVE}")


if __name__ == "__main__":
    main()
