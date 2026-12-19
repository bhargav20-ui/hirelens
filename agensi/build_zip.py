#!/usr/bin/env python3
"""Build the Agensi upload ZIP without tests or developer tooling."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parent
SKILL_DIR = ROOT / "hirelens-agent"
OUTPUT = ROOT / "dist" / "hirelens-job-match.zip"
MAX_SCRIPT_BYTES = 20 * 1024
MAX_ZIP_BYTES = 50 * 1024 * 1024


def build():
    if not (SKILL_DIR / "SKILL.md").is_file():
        raise SystemExit("Missing hirelens-agent/SKILL.md")
    for script in (SKILL_DIR / "scripts").glob("*.py"):
        if script.stat().st_size > MAX_SCRIPT_BYTES:
            raise SystemExit(f"Script exceeds the 20 KB guideline: {script.name}")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(OUTPUT, "w", compression=ZIP_DEFLATED) as archive:
        for path in sorted(SKILL_DIR.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts and path.suffix not in {".pyc", ".pyo"}:
                archive.write(path, path.relative_to(SKILL_DIR).as_posix())
    if OUTPUT.stat().st_size > MAX_ZIP_BYTES:
        OUTPUT.unlink(missing_ok=True)
        raise SystemExit("ZIP exceeds 50 MB")
    print(f"Created {OUTPUT} ({OUTPUT.stat().st_size} bytes); SKILL.md is at ZIP root.")


if __name__ == "__main__":
    build()
