#!/usr/bin/env python3
"""Automated code-review report for CI and local runs. Works on Windows, macOS, and Linux."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

REPORT = Path("code-review-report.md")


def run_git(*args: str) -> str:
    result = subprocess.run(
        ["git", *args],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout


def resolve_diff_range() -> str:
    event = os.environ.get("GITHUB_EVENT_NAME", "push")
    base_ref = os.environ.get("GITHUB_BASE_REF", "main")

    if event == "pull_request":
        subprocess.run(
            ["git", "fetch", "origin", base_ref, "--depth=1"],
            capture_output=True,
            check=False,
        )
        return f"origin/{base_ref}...HEAD"

    if subprocess.run(["git", "rev-parse", "HEAD~1"], capture_output=True).returncode == 0:
        return "HEAD~1..HEAD"
    return "HEAD"


def git_diff(diff_range: str, *extra: str) -> str:
    output = run_git("diff", diff_range, *extra)
    if not output.strip():
        output = run_git("diff", "HEAD", *extra)
    return output


def check_pattern(
    diff_text: str,
    severity: str,
    label: str,
    pattern: str,
    counts: dict[str, int],
    findings: list[str],
) -> None:
    matches = [line for line in diff_text.splitlines() if re.search(pattern, line)]
    if not matches:
        return

    counts[severity] = counts.get(severity, 0) + 1
    block = "\n".join(matches[:20])
    findings.append(f"### {severity} — {label}\n```\n{block}\n```\n")


def main() -> int:
    diff_range = os.environ.get("DIFF_RANGE") or resolve_diff_range()
    event = os.environ.get("GITHUB_EVENT_NAME", "push")

    changed_raw = run_git("diff", "--name-only", diff_range).strip()
    if not changed_raw:
        changed_raw = run_git("diff", "--name-only", "HEAD").strip()
    changed_files = [line for line in changed_raw.splitlines() if line]

    # Scan application code only (skip scripts, migrations, and this report tool).
    diff_text = git_diff(diff_range, "--", "app/", "tests/")
    app_diff = diff_text

    counts: dict[str, int] = {"Critical": 0, "High": 0}
    findings: list[str] = []

    check_pattern(
        diff_text,
        "Critical",
        "Possible secret in diff",
        r'(api[_-]?key|secret|password)\s*=\s*["\'][^"\']+',
        counts,
        findings,
    )
    check_pattern(
        diff_text,
        "Critical",
        "SlowAPIMiddleware global default (known crash)",
        r"SlowAPIMiddleware",
        counts,
        findings,
    )
    check_pattern(
        diff_text,
        "High",
        "Notes stored on admissions table (use admission_notes)",
        r"admissions\.notes_summary|notes_attachment_file_name",
        counts,
        findings,
    )
    check_pattern(
        diff_text,
        "High",
        "Invalid Tailwind align-center",
        r"align-center",
        counts,
        findings,
    )

    print_lines = [
        line for line in app_diff.splitlines() if line.startswith("+") and "print(" in line
    ]
    if print_lines:
        block = "\n".join(print_lines[:20])
        findings.append(f"### Medium — print() in application code\n```\n{block}\n```\n")

    lines = [
        "# Code Review Report (API)",
        "",
        f"**Event:** {event}",
        f"**Range:** `{diff_range}`",
        "",
        "## Changed files",
    ]
    if changed_files:
        lines.extend(f"- `{path}`" for path in changed_files)
    else:
        lines.append("- (none)")

    lines.extend(["", "## Automated findings"])
    if findings:
        lines.extend(findings)
    else:
        lines.append("- No automated critical/high issues in diff.")

    lines.extend(
        [
            "",
            "## Quality gates",
            "- Ruff: run in workflow or `python scripts/quality_check.py`",
            "- Pytest: run in workflow or `python scripts/quality_check.py`",
            "",
            "## Verdict",
        ]
    )

    critical = counts["Critical"]
    high = counts["High"]
    if critical > 0:
        lines.append(
            f"**Request changes** — {critical} critical finding(s), {high} high finding(s)."
        )
    elif high > 0:
        lines.append(f"**Approve with suggestions** — {high} high finding(s).")
    else:
        lines.append("**Approve** - no automated critical/high issues in diff.")

    lines.extend(
        [
            "",
            "_For full review, run the @code-reviewer agent in Cursor._",
        ]
    )

    report_text = "\n".join(lines) + "\n"
    REPORT.write_text(report_text, encoding="utf-8")
    print(report_text, end="")

    return 1 if critical > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
