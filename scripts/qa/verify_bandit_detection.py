"""Prove that Bandit reports a controlled synthetic security finding."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path


SYNTHETIC_VULNERABLE_SOURCE = """\
import subprocess


def synthetic_probe() -> None:
    subprocess.run("echo GPT02_SYNTHETIC_BANDIT_PROBE", shell=True, check=False)
"""


def main() -> int:
    """Run Bandit on an isolated temporary sample and require B602 detection."""
    with tempfile.TemporaryDirectory(prefix="gpt02-bandit-probe-") as temp_dir:
        sample = Path(temp_dir) / "synthetic_probe.py"
        sample.write_text(SYNTHETIC_VULNERABLE_SOURCE, encoding="utf-8")

        result = subprocess.run(
            ["bandit", "-q", "-f", "json", str(sample)],
            check=False,
            capture_output=True,
            text=True,
        )

    if result.returncode not in (0, 1):
        print(
            "ERROR: Bandit could not complete the controlled detector probe.",
            file=sys.stderr,
        )
        if result.stderr:
            print(result.stderr, file=sys.stderr)
        return 2

    try:
        report = json.loads(result.stdout)
    except json.JSONDecodeError:
        print("ERROR: Bandit did not return valid JSON.", file=sys.stderr)
        return 2

    findings = report.get("results", [])
    detected = any(
        isinstance(finding, dict) and finding.get("test_id") == "B602"
        for finding in findings
    )
    if not detected:
        print(
            "ERROR: Bandit did not detect the expected synthetic B602 finding.",
            file=sys.stderr,
        )
        return 1

    print("PASS: Bandit detected B602 in an isolated synthetic probe.")
    print("PASS: the probe was created in a temporary directory and not committed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
