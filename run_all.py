"""
Run both analyses in sequence.

    python run_all.py

Each project is a self-contained script, so this file only orchestrates them and
reports how long each one took. Both scripts need an internet connection.
"""
from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECTS = [
    ("Formula 1 2024 driver performance", ROOT / "f1_2024_driver_performance" / "main.py"),
    ("San Jose Sharks 2024-25 season", ROOT / "san_jose_sharks_2024_25" / "main.py"),
]


def main() -> int:
    failures = 0
    for name, script in PROJECTS:
        print(f"\n=== {name} ===")
        started = time.perf_counter()
        result = subprocess.run([sys.executable, str(script)], cwd=script.parent)
        elapsed = time.perf_counter() - started
        if result.returncode == 0:
            print(f"--- finished in {elapsed:.1f}s")
        else:
            failures += 1
            print(f"--- FAILED (exit code {result.returncode})")
    print(f"\n{failures} of {len(PROJECTS)} analyses failed." if failures else "\nAll analyses completed.")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
