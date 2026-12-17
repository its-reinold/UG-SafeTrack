"""Bandit static analysis with a strict target and line-level exception policy."""

from __future__ import annotations

import importlib.metadata
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from common import PolicyError, approved_exception, load_exceptions

VERSION = "1.9.4"
NOSEC = re.compile(r"#\s*nosec\s+(B\d{3})\s+--\s+(.{10,})", re.IGNORECASE)


def relpath(value: str, root: Path) -> str:
    path = Path(value)
    if path.is_absolute():
        try:
            path = path.resolve().relative_to(root.resolve())
        except ValueError:
            raise PolicyError("Bandit reported a file outside the repository.") from None
    return path.as_posix()


def check_suppressions(root: Path, exceptions: list[dict[str, Any]]) -> None:
    targets = [root / "backend/app", root / "backend/migrations"]
    for directory in targets:
        if not directory.is_dir():
            raise PolicyError(f"Bandit target is missing: {directory.relative_to(root)}")
        for path in directory.rglob("*.py"):
            for line, source in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if "# nosec" not in source.lower():
                    continue
                match = NOSEC.search(source)
                relative = path.relative_to(root).as_posix()
                if match is None:
                    raise PolicyError(f"Bare or broad Bandit suppression at {relative}:{line}.")
                candidate = {"rule_id": match.group(1).upper(), "path": relative, "line": line}
                if approved_exception("bandit", candidate, exceptions) is None:
                    raise PolicyError(
                        "Bandit suppression lacks an exact active Owner exception "
                        f"at {relative}:{line}."
                    )


def normalize(payload: Any, root: Path) -> list[dict[str, Any]]:
    if not isinstance(payload, dict) or not isinstance(payload.get("results"), list):
        raise PolicyError("Bandit JSON report is malformed.")
    findings = []
    for item in payload["results"]:
        if not isinstance(item, dict):
            raise PolicyError("Bandit report contains a malformed result.")
        findings.append(
            {
                "rule_id": item.get("test_id"),
                "path": relpath(str(item.get("filename", "")), root),
                "line": item.get("line_number"),
                "severity": item.get("issue_severity"),
                "confidence": item.get("issue_confidence"),
            }
        )
    return findings


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    try:
        if importlib.metadata.version("bandit") != VERSION:
            raise PolicyError("Bandit version does not match 1.9.4.")
        exceptions = load_exceptions(root)
        check_suppressions(root, exceptions)
        targets = ["backend/app", "backend/migrations"]
        with tempfile.TemporaryDirectory(prefix="ugst-bandit-") as temp:
            report = Path(temp) / "report.json"
            args = [
                sys.executable,
                "-m",
                "bandit",
                "-r",
                *targets,
                "--severity-level",
                "medium",
                "--confidence-level",
                "medium",
                "-f",
                "json",
                "-o",
                str(report),
            ]
            try:
                result = subprocess.run(args, cwd=root, text=True, capture_output=True, timeout=300)
            except subprocess.TimeoutExpired:
                raise PolicyError("Bandit timed out; source analysis is incomplete.") from None
            if not report.is_file():
                raise PolicyError("Bandit did not produce its required JSON report.")
            try:
                findings = normalize(json.loads(report.read_text(encoding="utf-8")), root)
            except (OSError, UnicodeDecodeError, json.JSONDecodeError, PolicyError):
                raise PolicyError("Bandit report could not be safely parsed.") from None
        if result.returncode == 0 and findings:
            raise PolicyError("Bandit returned success while reporting blocking findings.")
        if result.returncode not in {0, 1}:
            raise PolicyError("Bandit execution failed; raw output was suppressed.")
        if result.returncode == 1 and not findings:
            raise PolicyError("Bandit failed without a parseable finding; refusing PASS.")
        unapproved = []
        for finding in findings:
            exception = approved_exception("bandit", finding, exceptions)
            if exception is None:
                unapproved.append(finding)
                print(
                    f"BANDIT FINDING: rule={finding['rule_id']} severity={finding['severity']} "
                    f"confidence={finding['confidence']} path={finding['path']} "
                    f"line={finding['line']}; blocking"
                )
            else:
                print(
                    f"OWNER EXCEPTION: rule={finding['rule_id']} path={finding['path']} "
                    f"line={finding['line']} approval={exception['approval_reference']}"
                )
        if unapproved:
            return 1
        print(
            f"PASS: {len(findings)} Bandit finding(s) excepted."
            if findings
            else f"PASS: Bandit {VERSION}; backend/app and backend/migrations passed Medium/Medium."
        )
        return 0
    except (
        PolicyError,
        OSError,
        importlib.metadata.PackageNotFoundError,
        subprocess.SubprocessError,
    ) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
