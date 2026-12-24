"""Write SHA-256 digests for all ZIP distribution packages."""
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
OUTPUT = DIST / "SHA256SUMS.txt"


def digest(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(block)
    return hasher.hexdigest()


def main() -> None:
    expected = {"KCSkill-win-x64.zip", "KCSkill-Agent-Skill.zip"}
    archives = [DIST / name for name in sorted(expected)]
    if not all(path.is_file() for path in archives):
        raise SystemExit("Expected Windows and Agent Skill ZIPs were not found in dist.")
    lines = [f"{digest(path)}  {path.name}" for path in archives]
    OUTPUT.write_text("\n".join(lines) + "\n", encoding="ascii")
    print(f"Checksums written: {OUTPUT}")


if __name__ == "__main__":
    main()
