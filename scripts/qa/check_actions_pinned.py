"""Fail when a GitHub Actions workflow uses a mutable action reference."""

from __future__ import annotations

import re
import sys
from pathlib import Path

WORKFLOW_DIR = Path(".github/workflows")
USES_PATTERN = re.compile(r"^\s*(?:-\s*)?uses:\s*([^\s]+)@([^\s#]+)", re.MULTILINE)
FULL_COMMIT_SHA = re.compile(r"^[0-9a-f]{40}$")


def main() -> int:
    """Validate that every third-party/local action reference is immutable."""
    workflow_files = sorted(
        (*WORKFLOW_DIR.glob("*.yml"), *WORKFLOW_DIR.glob("*.yaml"))
    )
    if not workflow_files:
        print(f"ERROR: no workflow files found under {WORKFLOW_DIR}", file=sys.stderr)
        return 1

    failures: list[str] = []
    references = 0
    for workflow in workflow_files:
        content = workflow.read_text(encoding="utf-8")
        for action, ref in USES_PATTERN.findall(content):
            references += 1
            if not FULL_COMMIT_SHA.fullmatch(ref):
                failures.append(f"{workflow}: {action}@{ref}")

    if failures:
        print("Mutable GitHub Actions references are not allowed:")
        for failure in failures:
            print(f"  - {failure}")
        return 1

    print(
        f"PASS: {references} action reference(s) across "
        f"{len(workflow_files)} workflow file(s) use full commit SHAs."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
