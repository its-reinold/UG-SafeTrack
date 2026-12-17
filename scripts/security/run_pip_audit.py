"""pip-audit runtime + development dependency audit with fail-closed parsing."""

from __future__ import annotations

import importlib.metadata
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

from common import PolicyError, approved_exception, load_exceptions

VERSION = "2.10.1"


def normalize(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, dict) and isinstance(payload.get("dependencies"), list):
        packages = payload["dependencies"]
    elif isinstance(payload, list):
        packages = payload
    else:
        raise PolicyError("pip-audit JSON has an unsupported schema.")
    output: list[dict[str, Any]] = []
    for package in packages:
        if not isinstance(package, dict) or not isinstance(package.get("vulns", []), list):
            raise PolicyError("pip-audit dependency record is malformed.")
        for vuln in package.get("vulns", []):
            if not isinstance(vuln, dict) or not vuln.get("id"):
                raise PolicyError("pip-audit returned a finding without an advisory ID.")
            output.append(
                {
                    "advisory_id": vuln["id"],
                    "package": str(package.get("name", "")),
                    "version": str(package.get("version", "")),
                }
            )
    return output


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    try:
        if importlib.metadata.version("pip-audit") != VERSION:
            raise PolicyError("pip-audit version does not match 2.10.1.")
        exceptions = load_exceptions(root)
        requirements = root / "requirements-dev.txt"
        if not requirements.is_file():
            raise PolicyError("requirements-dev.txt is missing.")
        args = [
            sys.executable,
            "-m",
            "pip_audit",
            "-r",
            str(requirements),
            "--format=json",
            "--progress-spinner=off",
        ]
        try:
            result = subprocess.run(args, cwd=root, text=True, capture_output=True, timeout=900)
        except subprocess.TimeoutExpired:
            raise PolicyError("pip-audit timed out; audit is incomplete.") from None
        try:
            findings = normalize(json.loads(result.stdout))
        except (json.JSONDecodeError, PolicyError):
            raise PolicyError(
                "pip-audit produced no valid advisory report; resolver/network errors block CI."
            ) from None
        if result.returncode == 0 and findings:
            raise PolicyError("pip-audit returned success while reporting advisories.")
        if result.returncode not in {0, 1}:
            raise PolicyError("pip-audit failed; raw scanner output was suppressed.")
        if result.returncode == 1 and not findings:
            raise PolicyError("pip-audit failed without advisory findings; refusing PASS.")
        unapproved = []
        for finding in findings:
            exception = approved_exception("pip-audit", finding, exceptions)
            if exception is None:
                unapproved.append(finding)
                print(
                    f"DEPENDENCY ADVISORY: id={finding['advisory_id']} "
                    f"package={finding['package']} version={finding['version']}; blocking"
                )
            else:
                print(
                    f"OWNER EXCEPTION: id={finding['advisory_id']} "
                    f"package={finding['package']} version={finding['version']} "
                    f"approval={exception['approval_reference']}"
                )
        if unapproved:
            return 1
        print(
            f"PASS: {len(findings)} advisory finding(s) excepted."
            if findings
            else f"PASS: pip-audit {VERSION}; requirements-dev.txt graph has no known advisories."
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
