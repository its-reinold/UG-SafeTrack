"""Disposable scanner acceptance fixtures; generated data is never committed."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from common import PolicyError, matches, validate_exception

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / ".gitleaks.toml"
WRAPPER = ROOT / "scripts/security/run_gitleaks.py"


def require(ok: bool, message: str) -> None:
    if not ok:
        raise RuntimeError(message)


def run(
    args: list[str], cwd: Path, timeout: int = 180, env: dict[str, str] | None = None
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        args, cwd=cwd, env=env, text=True, capture_output=True, timeout=timeout, check=False
    )


def git(cwd: Path, *args: str) -> str:
    result = run(["git", *args], cwd)
    require(result.returncode == 0, "Temporary Git fixture command failed.")
    return result.stdout.strip()


def init_repo(cwd: Path) -> str:
    git(cwd, "init", "-q")
    git(cwd, "config", "user.name", "UG-SafeTrack Fixture")
    git(cwd, "config", "user.email", "fixture@example.invalid")
    (cwd / "README.txt").write_text("Clean synthetic fixture.\n", encoding="utf-8")
    git(cwd, "add", "README.txt")
    git(cwd, "commit", "-qm", "fixture: clean baseline")
    return git(cwd, "rev-parse", "HEAD")


def wrapper(
    repository: Path, event_name: str, event: dict[str, Any]
) -> subprocess.CompletedProcess[str]:
    event_file = repository / "event.json"
    event_file.write_text(json.dumps(event), encoding="utf-8")
    env = os.environ.copy()
    env["GITHUB_EVENT_NAME"] = event_name
    env["GITHUB_EVENT_PATH"] = str(event_file)
    return run([sys.executable, str(WRAPPER)], repository, timeout=120, env=env)


def test_gitleaks() -> None:
    require(shutil.which("gitleaks") is not None, "Gitleaks is not installed.")
    require(CONFIG.is_file(), "Gitleaks config is absent.")
    with tempfile.TemporaryDirectory(prefix="ugst-gitleaks-clean-") as temp:
        repo = Path(temp)
        init_repo(repo)
        clean = wrapper(repo, "workflow_dispatch", {})
        require(
            clean.returncode == 0 and "PASS:" in clean.stdout, "Clean Git fixture did not pass."
        )
        missing_before = wrapper(
            repo,
            "push",
            {"before": "f" * 40, "after": git(repo, "rev-parse", "HEAD")},
        )
        require(
            missing_before.returncode == 0
            and "push-before commit is unavailable" in missing_before.stdout
            and "PASS:" in missing_before.stdout,
            "Missing push-before commit did not fall back to a full-history scan.",
        )

    with tempfile.TemporaryDirectory(prefix="ugst-gitleaks-history-") as temp:
        repo = Path(temp)
        base = init_repo(repo)
        # Build a GitHub-token-shaped canary only at runtime.
        canary = "ghp_" + "aB3dE6gH9jK2mN5pQ8sT1vW4xY7zA0cD3fGH"
        allow_marker = "# gitleaks" + ":" + "allow"
        (repo / "canary.txt").write_text(
            "temporary_value=" + canary + " " + allow_marker + "\n", encoding="utf-8"
        )
        git(repo, "add", "canary.txt")
        git(repo, "commit", "-qm", "fixture: add generated token canary")
        head = git(repo, "rev-parse", "HEAD")
        event = {"pull_request": {"base": {"sha": base}, "head": {"sha": head}}}
        detected = wrapper(repo, "pull_request", event)
        output = detected.stdout + detected.stderr
        require(
            detected.returncode == 1,
            f"PR range scan did not block a generated canary "
            f"(wrapper exit={detected.returncode}; "
            f"stdout={detected.stdout.strip()!r}; "
            f"stderr={detected.stderr.strip()!r}).",
        )
        require(canary not in output, "Generated canary leaked into scanner console output.")
        require("SECRET FINDING" in detected.stdout, "Redacted finding metadata was not shown.")

        (repo / "canary.txt").unlink()
        git(repo, "add", "-u")
        git(repo, "commit", "-qm", "fixture: remove generated token canary")
        history = wrapper(repo, "workflow_dispatch", {})
        history_output = history.stdout + history.stderr
        require(history.returncode == 1, "Full-history scan missed the removed canary.")
        require(canary not in history_output, "Historical scan output exposed the canary.")

        integration_push = wrapper(
            repo,
            "push",
            {
                "ref": "refs/heads/integration/stage0-wave2",
                "before": head,
                "after": git(repo, "rev-parse", "HEAD"),
            },
        )
        integration_output = integration_push.stdout + integration_push.stderr
        require(
            integration_push.returncode == 1 and "SECRET FINDING" in integration_push.stdout,
            "Integration-branch push did not scan full history for the removed canary.",
        )
        require(
            canary not in integration_output,
            "Integration-branch history scan exposed the generated canary.",
        )

        invalid = {
            "pull_request": {
                "base": {"sha": "f" * 40},
                "head": {"sha": git(repo, "rev-parse", "HEAD")},
            }
        }
        blocked = wrapper(repo, "pull_request", invalid)
        require(blocked.returncode == 2, "Missing non-zero PR base did not fail closed.")
        require(
            "unavailable" in blocked.stderr.lower(), "Missing PR range was not safely explained."
        )

    now = datetime.now(UTC)
    approved = {
        "scanner": "gitleaks",
        "fingerprint": "fixture-fingerprint:exact",
        "reason": "Synthetic test exception to validate exact-fingerprint matching.",
        "approved_by": "its-reinold",
        "approval_reference": "https://github.com/its-reinold/UG-SafeTrack/pull/999",
        "approved_at": now.isoformat(),
        "expires_at": (now + timedelta(days=7)).isoformat(),
    }
    validate_exception(approved, now)
    require(
        matches("gitleaks", {"fingerprint": "fixture-fingerprint:exact"}, approved),
        "Exact fingerprint exception failed to match.",
    )
    require(
        not matches("gitleaks", {"fingerprint": "fixture-fingerprint:adjacent"}, approved),
        "Exception incorrectly matched an adjacent fingerprint.",
    )
    expired = dict(approved)
    expired["expires_at"] = (now - timedelta(seconds=1)).isoformat()
    try:
        validate_exception(expired, now)
    except PolicyError:
        pass
    else:
        raise RuntimeError("Expired Owner exception was accepted.")
    print(
        "PASS: clean scan, PR-range detection, redaction, "
        "removed-secret and integration-push history scans, incomplete-range rejection, "
        "and exact exception policy."
    )


def parse_audit(output: str) -> tuple[bool, int]:
    try:
        data = json.loads(output)
    except json.JSONDecodeError:
        return False, 0
    dependencies = data.get("dependencies") if isinstance(data, dict) else data
    if not isinstance(dependencies, list):
        return False, 0
    total = sum(
        len(item.get("vulns", []))
        for item in dependencies
        if isinstance(item, dict) and isinstance(item.get("vulns", []), list)
    )
    return True, total


def test_pip_audit() -> None:
    with tempfile.TemporaryDirectory(prefix="ugst-pip-audit-") as temp:
        directory = Path(temp)
        clean_req = directory / "clean.txt"
        clean_req.write_text("# Empty dependency graph: clean control.\n", encoding="utf-8")
        clean = run(
            [
                sys.executable,
                "-m",
                "pip_audit",
                "-r",
                str(clean_req),
                "--format=json",
                "--progress-spinner=off",
            ],
            directory,
            timeout=300,
        )
        valid, count = parse_audit(clean.stdout)
        require(
            clean.returncode == 0 and valid and count == 0, "Clean pip-audit control did not pass."
        )

        vulnerable_req = directory / "vulnerable.txt"
        vulnerable_req.write_text("urllib3==1.26.4\n", encoding="utf-8")
        vulnerable = run(
            [
                sys.executable,
                "-m",
                "pip_audit",
                "-r",
                str(vulnerable_req),
                "--format=json",
                "--progress-spinner=off",
            ],
            directory,
            timeout=300,
        )
        valid_vulnerable, vulnerabilities = parse_audit(vulnerable.stdout)
        require(
            vulnerable.returncode == 1 and valid_vulnerable and vulnerabilities > 0,
            "urllib3==1.26.4 did not produce a blocking pip-audit advisory.",
        )
    print("PASS: clean pip-audit control and vulnerable urllib3 fixture behaved as expected.")


def test_bandit() -> None:
    with tempfile.TemporaryDirectory(prefix="ugst-bandit-") as temp:
        directory = Path(temp)
        unsafe_directory = directory / "unsafe"
        unsafe_directory.mkdir()
        unsafe = unsafe_directory / "unsafe_fixture.py"
        unsafe.write_text(
            "import subprocess\n"
            "subprocess.Popen(['echo', 'synthetic'], shell=True)\n"
            "eval('1 + 1')\n",
            encoding="utf-8",
        )
        bad_report = directory / "bad.json"
        bad = run(
            [
                sys.executable,
                "-m",
                "bandit",
                "-r",
                str(unsafe_directory),
                "--severity-level",
                "medium",
                "--confidence-level",
                "medium",
                "-f",
                "json",
                "-o",
                str(bad_report),
            ],
            directory,
        )
        require(bad_report.is_file(), "Bandit did not create the unsafe fixture report.")
        findings = json.loads(bad_report.read_text(encoding="utf-8")).get("results", [])
        found_rules = sorted({item.get("test_id") for item in findings})
        require(
            bad.returncode == 1 and "B307" in found_rules and "B602" in found_rules,
            f"Bandit did not detect expected B307/B602 fixtures "
            f"(exit={bad.returncode}; rules={found_rules}).",
        )

        clean_directory = directory / "clean"
        clean_directory.mkdir()
        clean = clean_directory / "clean_fixture.py"
        clean.write_text("value = 1\nprint(value)\n", encoding="utf-8")
        clean_report = directory / "clean.json"
        good = run(
            [
                sys.executable,
                "-m",
                "bandit",
                "-r",
                str(clean_directory),
                "--severity-level",
                "medium",
                "--confidence-level",
                "medium",
                "-f",
                "json",
                "-o",
                str(clean_report),
            ],
            directory,
        )
        require(clean_report.is_file(), "Bandit did not create the clean fixture report.")
        clean_findings = json.loads(clean_report.read_text(encoding="utf-8")).get("results", [])
        require(good.returncode == 0 and not clean_findings, "Clean Bandit fixture did not pass.")
    print("PASS: Bandit flagged synthetic B602 and accepted a clean Python fixture.")


def test_gitignore() -> None:
    ignore = ROOT / ".gitignore"
    require(ignore.is_file(), "Root .gitignore is missing.")
    with tempfile.TemporaryDirectory(prefix="ugst-gitignore-") as temp:
        directory = Path(temp)
        shutil.copyfile(ignore, directory / ".gitignore")
        git(directory, "init", "-q")
        for filename in (".env", ".env.local", ".env.production"):
            (directory / filename).write_text("DUMMY=disposable\n", encoding="utf-8")
            require(
                run(["git", "check-ignore", "-q", filename], directory).returncode == 0,
                f"{filename} is not ignored.",
            )
        (directory / ".env.example").write_text("DUMMY=sample\n", encoding="utf-8")
        require(
            run(["git", "check-ignore", "-q", ".env.example"], directory).returncode == 1,
            ".env.example is incorrectly ignored.",
        )
        git(directory, "add", "-A")
        tracked = set(git(directory, "ls-files").splitlines())
        require(".env.example" in tracked, "Sample configuration is not stageable.")
        require(
            not tracked.intersection({".env", ".env.local", ".env.production"}),
            "Ordinary Git staging included a local environment file.",
        )
    print("PASS: ordinary Git staging ignores .env and .env.* but preserves .env.example.")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("suite", choices=("gitleaks", "pip-audit", "bandit", "gitignore"))
    suite = parser.parse_args().suite
    try:
        {
            "gitleaks": test_gitleaks,
            "pip-audit": test_pip_audit,
            "bandit": test_bandit,
            "gitignore": test_gitignore,
        }[suite]()
        return 0
    except (
        RuntimeError,
        PolicyError,
        OSError,
        subprocess.SubprocessError,
        json.JSONDecodeError,
    ) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
