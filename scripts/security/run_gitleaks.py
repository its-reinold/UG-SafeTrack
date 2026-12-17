"""Scan only verified Git ranges; suppress raw scanner output."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from common import PolicyError, approved_exception, load_exceptions

VERSION = "8.30.1"
SHA = re.compile(r"^[0-9a-f]{40}$")
ZERO = "0" * 40


def fail(message: str, code: int = 2) -> int:
    print(f"BLOCKED: {message}", file=sys.stderr)
    return code


def git(args: list[str], cwd: Path) -> str:
    p = subprocess.run(["git", *args], cwd=cwd, text=True, capture_output=True, timeout=30)
    if p.returncode:
        raise PolicyError("Git history validation failed.")
    return p.stdout.strip()


def require_commit(value: str, label: str, cwd: Path) -> None:
    if not SHA.fullmatch(value):
        raise PolicyError(f"Required {label} SHA is missing or malformed.")
    p = subprocess.run(
        ["git", "cat-file", "-e", f"{value}^{{commit}}"],
        cwd=cwd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        timeout=30,
    )
    if p.returncode:
        raise PolicyError(
            f"Required {label} commit object is unavailable; scan cannot be complete."
        )


def reject_inline_suppressions(cwd: Path) -> None:
    marker = "gitleaks" + ":" + "allow"
    suffixes = {".py", ".toml", ".yaml", ".yml", ".json", ".sh"}
    ignored = {".git", ".venv", "venv", "__pycache__", ".pytest_cache"}
    for path in cwd.rglob("*"):
        if (
            not path.is_file()
            or path.suffix.lower() not in suffixes
            or any(x in ignored for x in path.parts)
        ):
            continue
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError):
            continue
        if any(marker in line.lower() for line in lines):
            raise PolicyError(
                "Inline Gitleaks allow-comments are prohibited; "
                "use an exact Owner-approved fingerprint."
            )


def scan_range(event_name: str, event_path: Path, cwd: Path) -> str:
    try:
        event: dict[str, Any] = json.loads(event_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PolicyError("GitHub event payload is unavailable or invalid.") from exc
    if event_name == "pull_request":
        pr = event.get("pull_request")
        if not isinstance(pr, dict):
            raise PolicyError("Pull-request event has no pull_request object.")
        base = str((pr.get("base") or {}).get("sha") or "")
        head = str((pr.get("head") or {}).get("sha") or "")
        require_commit(base, "PR base", cwd)
        require_commit(head, "PR head", cwd)
        return f"--all {base}..{head}"
    if event_name == "push":
        before, after = event.get("before"), str(event.get("after") or "")
        require_commit(after, "push after", cwd)
        if git(["rev-parse", "HEAD"], cwd) != after:
            raise PolicyError("Checked-out push commit differs from event after SHA.")
        ref = event.get("ref")
        if isinstance(ref, str) and ref.startswith("refs/heads/integration/"):
            print("NOTICE: integration branch push requires a full-history secret scan.")
            return "--all"
        if before == ZERO:
            return "--all"
        if not isinstance(before, str) or not SHA.fullmatch(before):
            print(
                "NOTICE: push-before SHA is missing or malformed; "
                "falling back to a full-history scan."
            )
            return "--all"
        previous = subprocess.run(
            ["git", "cat-file", "-e", f"{before}^{{commit}}"],
            cwd=cwd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=30,
            check=False,
        )
        if previous.returncode != 0:
            print("NOTICE: push-before commit is unavailable; falling back to a full-history scan.")
            return "--all"
        return f"--all {before}..{after}"
    if event_name in {"workflow_dispatch", "schedule"}:
        require_commit(git(["rev-parse", "HEAD"], cwd), "checked-out HEAD", cwd)
        return "--all"
    raise PolicyError(f"Unsupported event: {event_name!r}.")


def main() -> int:
    root, cwd = Path(__file__).resolve().parents[2], Path.cwd()
    binary = shutil.which("gitleaks")
    if binary is None:
        return fail("Gitleaks executable is unavailable.")
    try:
        version = subprocess.run([binary, "version"], text=True, capture_output=True, timeout=15)
        versions = re.findall(r"\b\d+\.\d+\.\d+\b", version.stdout + version.stderr)
        if version.returncode or VERSION not in versions:
            return fail("Gitleaks does not match pinned version 8.30.1.")
        exceptions = load_exceptions(root)
        reject_inline_suppressions(cwd)
        event_path = os.environ.get("GITHUB_EVENT_PATH")
        event_name = os.environ.get("GITHUB_EVENT_NAME", "")
        if not event_path:
            raise PolicyError("GITHUB_EVENT_PATH is required.")
        log_opts = scan_range(event_name, Path(event_path), cwd)
        config = root / ".gitleaks.toml"
        if not config.is_file():
            raise PolicyError("Gitleaks configuration is missing.")
        with tempfile.TemporaryDirectory(prefix="ugst-gitleaks-") as temp:
            report = Path(temp) / "report.json"
            args = [
                binary,
                "git",
                "--redact",
                "--ignore-gitleaks-allow",
                "--config",
                str(config),
                "--report-format",
                "json",
                "--report-path",
                str(report),
                "--exit-code",
                "1",
                "--log-opts",
                log_opts,
                ".",
            ]
            try:
                result = subprocess.run(args, cwd=cwd, text=True, capture_output=True, timeout=600)
            except subprocess.TimeoutExpired:
                return fail("Gitleaks timed out.")
            if not report.is_file():
                return fail("Gitleaks did not produce its required report.")
            try:
                payload = json.loads(report.read_text(encoding="utf-8"))
            except (OSError, UnicodeDecodeError, json.JSONDecodeError):
                return fail("Gitleaks report is malformed.")
            if not isinstance(payload, list) or any(not isinstance(x, dict) for x in payload):
                return fail("Gitleaks report schema is invalid.")
            findings = [
                {
                    "rule_id": item.get("RuleID"),
                    "path": item.get("File"),
                    "line": item.get("StartLine"),
                    "commit": item.get("Commit"),
                    "fingerprint": item.get("Fingerprint"),
                }
                for item in payload
            ]
        if result.returncode == 0 and findings:
            return fail("Gitleaks returned success with findings.")
        if result.returncode not in {0, 1}:
            return fail("Gitleaks execution failed; raw output suppressed.")
        if result.returncode == 1 and not findings:
            return fail("Gitleaks failed without a parseable finding.")
        unapproved = []
        for finding in findings:
            exception = approved_exception("gitleaks", finding, exceptions)
            if exception is None:
                unapproved.append(finding)
                print(
                    f"SECRET FINDING: rule={finding['rule_id']} path={finding['path']} "
                    f"line={finding['line']} commit={finding['commit']} secret=[REDACTED]"
                )
            else:
                print(
                    f"OWNER EXCEPTION: rule={finding['rule_id']} path={finding['path']} "
                    f"line={finding['line']} approval={exception['approval_reference']}"
                )
        if unapproved:
            return 1
        print(
            f"PASS: {len(findings)} finding(s) approved."
            if findings
            else f"PASS: Gitleaks {VERSION}; selected range scanned without findings."
        )
        return 0
    except (PolicyError, OSError, subprocess.SubprocessError) as exc:
        return fail(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
