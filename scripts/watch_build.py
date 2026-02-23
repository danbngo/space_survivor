from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WATCH_EXTENSIONS = {".py", ".toml", ".md"}
WATCH_DIRS = [ROOT / "src", ROOT / "tests"]
WATCH_FILES = [ROOT / "pyproject.toml"]


def snapshot() -> dict[str, float]:
    state: dict[str, float] = {}
    for watch_dir in WATCH_DIRS:
        if not watch_dir.exists():
            continue
        for path in watch_dir.rglob("*"):
            if not path.is_file():
                continue
            if path.suffix.lower() not in WATCH_EXTENSIONS:
                continue
            state[str(path)] = path.stat().st_mtime
    for path in WATCH_FILES:
        if path.exists():
            state[str(path)] = path.stat().st_mtime
    return state


def run_build() -> int:
    print("\n[build] Running PyInstaller...")
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "PyInstaller",
            "--onefile",
            "--name",
            "DungeonCrawler",
            "src/game_engine/__main__.py",
        ],
        cwd=ROOT,
    )
    if result.returncode == 0:
        print("[build] Success -> dist/DungeonCrawler.exe")
    else:
        print(f"[build] Failed with code {result.returncode}")
    return result.returncode


def main() -> None:
    print("Watching for changes. Press Ctrl+C to stop.")
    print("Tracks: src/, tests/, pyproject.toml")

    previous = snapshot()
    run_build()

    try:
        while True:
            time.sleep(1.0)
            current = snapshot()
            if current != previous:
                changed = sorted(set(current.keys()) ^ set(previous.keys()))
                if not changed:
                    changed = [
                        key
                        for key, value in current.items()
                        if previous.get(key) != value
                    ]
                print("\n[watch] Change detected:")
                for entry in changed[:8]:
                    rel = Path(entry).relative_to(ROOT)
                    print(f"  - {rel}")
                if len(changed) > 8:
                    print(f"  ... and {len(changed) - 8} more")
                run_build()
                previous = current
    except KeyboardInterrupt:
        print("\nWatcher stopped.")


if __name__ == "__main__":
    main()
