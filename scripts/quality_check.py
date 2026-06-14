#!/usr/bin/env python3
"""Run all API quality gates locally. Works on Windows, macOS, and Linux.

Usage:
  python scripts/quality_check.py
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(command: list[str], **kwargs) -> None:
    print(f"\n>>> {' '.join(command)}")
    result = subprocess.run(command, cwd=ROOT, **kwargs)
    if result.returncode != 0:
        sys.exit(result.returncode)


def main() -> None:
    env = os.environ.copy()
    env.setdefault("RATE_LIMIT_ENABLED", "false")

    run(["ruff", "check", "app", "tests"])
    run([sys.executable, "-m", "pytest", "tests/", "-q"], env=env)
    run([sys.executable, "scripts/ci_code_review.py"], env=env)

    print("\nAll quality checks passed.")


if __name__ == "__main__":
    main()
