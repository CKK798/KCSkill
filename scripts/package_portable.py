"""Package the Windows executable and its quick-start guide into a portable ZIP."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
EXE = ROOT / "dist" / "KCSkill.exe"
README = ROOT / "README.md"
ARCHIVE = ROOT / "dist" / "KCSkill-win-x64.zip"


def main() -> None:
    if not EXE.is_file():
        raise SystemExit(f"Executable not found: {EXE}")
    with ZipFile(ARCHIVE, "w", compression=ZIP_DEFLATED) as bundle:
        bundle.write(EXE, "KCSkill.exe")
        bundle.write(README, "README.md")
    print(f"Portable package created: {ARCHIVE}")


if __name__ == "__main__":
    main()
