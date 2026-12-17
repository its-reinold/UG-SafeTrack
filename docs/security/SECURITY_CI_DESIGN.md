# UG-SafeTrack Security CI Design

**Task ID:** `UGST-IMPL-STAGE0-SECURITY-DESIGN-006`  
**Agent:** GPT-01 — Implementation Engineer  
**Recipient:** ChatGPT Main — Engineering Manager  
**Document status:** Proposed technical design; not an implementation or an approved security policy  
**Design baseline:** `chore/stage-0-governance-and-docs`  
**Baseline commit:** `06d5e8b6fe319e66ce57d22e5b67dc7c8a3f93bc`  
**Previous assessment:** `UGST-IMPL-STAGE0-SECURITY-READINESS-005`  
**Research checked:** 2026-12-17

> **Scope boundary:** This document specifies a future security-CI implementation. It does not add scanners, dependencies, workflow files, configuration, suppressions, or application code. The current CI remains unchanged. All recommendations remain subject to Engineering Manager coordination and Project Owner acceptance.

---

## 1. Executive Summary

UG-SafeTrack currently has a useful quality and runtime baseline but no security-scanning job in the canonical branch. The existing workflow verifies Ruff formatting/linting, mypy, PostgreSQL-backed pytest, Docker Compose startup, and the `/health` and `/ready` probes. Those checks are valuable, but they do not replace secret detection, Python static security analysis, or dependency-advisory auditing.

This design proposes three complementary controls:

1. **Secret detection:** verify and enable GitHub Secret Scanning / push protection where available, then add the Gitleaks CLI as an independent read-only PR/push and scheduled Git-history scanner. Gitleaks is the preferred open-source CLI candidate, not an unconditional selection: upstream describes the project as feature-complete and says future work is focused on security fixes. Reassess maintenance before adoption and periodically afterwards.
2. **Dependency vulnerabilities:** use `pip-audit` against `requirements-dev.txt`. That file recursively includes `backend/requirements.txt`, so one input covers both runtime and development dependencies currently represented by the repository. The current repository has version ranges rather than a committed resolved lockfile; results can therefore change as indexes/advisories and compatible releases change.
3. **Python SAST:** use Bandit against `backend/app` and `backend/migrations`, gating Medium-or-higher severity with Medium-or-higher confidence. Tests are not the target of the initial production-code gate.

Create a separate future workflow, `.github/workflows/security.yml`, with read-only permissions and independent jobs. Keep it parallel to the existing `.github/workflows/ci.yml`; do not add scanner steps to the existing PostgreSQL or Compose jobs. A PR must not receive a green security result when a scanner fails to initialize, cannot obtain the required Git history, or cannot reach its advisory source.

The tool versions reviewed on 2026-12-16 are Bandit **1.9.4**, pip-audit **2.10.1**, and Gitleaks **8.30.1**. These are version baselines for a future implementation, not dependency changes made by this task. The current pip-audit CLI reference reviewed for v2.10.1 does not document a `--strict` option; the proposed command deliberately does not use it.

No security scan was executed for this documentation-only task. GitHub repository secret-scanning and push-protection settings were not inspected, so their current enabled/disabled state remains **NOT VERIFIED**.

## 2. Existing CI and Dependency Inventory

### 2.1 Canonical baseline

The actual canonical branch HEAD inspected for this document is:

```text
Branch: chore/stage-0-governance-and-docs
SHA:    06d5e8b6fe319e66ce57d22e5b67dc7c8a3f93bc
Main:   70d4623d64d6d7ee84b2776f351fd92897732547
```

The user-supplied reference commit `8156122dad41a4dc278ba7feac24ccefdf1b67b0` is the head of the separate Stage 0 reconciliation PR #9; it is not the canonical base HEAD used to create this design branch.

### 2.2 Current CI workflow

Only one workflow is present in the inspected canonical baseline:

`.github/workflows/ci.yml`

| Area | Current behavior | Security-design implication |
|---|---|---|
| Push trigger | `main` and `feat/**` | Preserve existing triggers; add future security workflow independently. |
| Pull request trigger | `main` and `chore/stage-0-governance-and-docs` | Align future security PR trigger targets with the canonical integration branch. |
| Permissions | `contents: read` | Retain least privilege; no PR comments or repository writes are needed. |
| Backend job | Python 3.12, PostgreSQL 17 service, Ruff, mypy, pytest | Do not insert scanners into this job or change its database lifecycle. |
| Compose job | Compose config/build/start, health/readiness checks, teardown | Keep independent from scanner jobs. |
| Action references | Checkout and setup-python are pinned to full commit SHAs | Retain full-SHA pinning for every future third-party action. |

The workflow currently has two jobs: `backend-quality-and-postgres-tests` and `compose-smoke-test`. It does not invoke Bandit, pip-audit, Gitleaks, or another dedicated security scanner.

### 2.3 Dependency manifests and lockfiles

| Path | Role | Relevant observation |
|---|---|---|
| `backend/requirements.txt` | Runtime requirements | FastAPI, Uvicorn, SQLAlchemy, Alembic, psycopg, and pydantic-settings use bounded version ranges. |
| `requirements-dev.txt` | Development/test requirements | Includes `-r backend/requirements.txt`, then HTTPX, pytest, Ruff, and mypy. |
| `pyproject.toml` | Tool configuration | Contains Ruff and mypy configuration; it is not a PEP 621 project dependency manifest. |
| `pytest.ini` | Test discovery/configuration | Uses `tests`, sets `backend` on the Python path, and uses `-ra`. |
| Lockfiles | Not present in inspected baseline | No uv, Poetry, Pipenv, PDM, or requirements lockfile was found. |

**Correct pip-audit input:** `requirements-dev.txt`. Its nested include means it covers the current runtime requirements and the development/test requirements in a single resolution. Auditing only `backend/requirements.txt` would omit development tools and test dependencies that run in CI. Auditing both files separately is unnecessary for the first gate and can create duplicate findings.

The absence of a lockfile means the resolver selects compatible versions within current ranges at scan time. A passing audit is evidence about that resolved environment, not a guarantee that a later resolution will be identical. Introduce a committed lock/resolution strategy in a separate dependency-management decision; do not silently convert the project to a new packaging tool in this task.

### 2.4 Python source and tests

The security-relevant Python paths in the inspected baseline include:

- `backend/app/` — FastAPI application, configuration, logging, request context, exceptions, and database session infrastructure.
- `backend/migrations/` — Alembic environment; migration history is not yet populated with business migrations.
- `tests/` — API client and foundation, health, and readiness tests.

Bandit should initially target application and migration code, not synthetic test fixtures. The tests contain deliberately synthetic credential-like strings used to verify redaction behavior. Those fixtures are useful tests, not live credentials, but they may require carefully scoped secret-scanner false-positive handling after an actual scan. No Gitleaks finding is asserted by this design.

### 2.5 Current repository hygiene observation

The root `.gitignore` ignores `.env`, but does not currently ignore all `.env.*` names. `backend/.dockerignore` excludes `.env.*` for Docker build context, which does **not** prevent Git from staging those files. A future, separately authorized hardening change should evaluate a root Git ignore rule such as `.env.*` with an explicit `!.env.example` exception. This task does not change `.gitignore`.

## 3. Security Threat and Coverage Matrix

| Threat / failure mode | GitHub Secret Scanning | Gitleaks CLI | TruffleHog | pip-audit | Bandit |
|---|---|---|---|---|---|
| Supported provider-token patterns | Strong coverage for GitHub-supported patterns | Broad pattern/entropy rules | Broad detectors; may verify provider credentials | No | No |
| Custom or organization-specific secret patterns | Custom-pattern capability depends on GitHub settings/plan | Configurable rules and allowlists | Custom detectors | No | No |
| PR commit secret detection | Native PR alerts/checks subject to settings and feature availability | Yes, if correct base/head history is available | Yes | No | No |
| New push detection | Provider-supported patterns and push protection where enabled | Yes, compare pushed commit range | Yes | No | No |
| Entire Git-history scan | Scans repository history for supported patterns | Yes, with full Git history/all refs | Yes | No | No |
| Known Python package CVEs | No | No | No | **Primary purpose** | No |
| Python AST security patterns | No | No | No | No | **Primary purpose** |
| OS packages / container base-image CVEs | No | No | No | No | No |
| Runtime exploitability / penetration testing | No | No | No | No | No |

These tools are complementary. A clean result from one does not imply coverage by another. In particular, none of these tools replaces Docker/base-image scanning, DAST, penetration testing, access-control tests, or operational security review.

## 4. pip-audit Technical Design

### 4.1 Selection and input

**Recommendation: adopt pip-audit as the Python dependency-advisory gate.**

Input:

```bash
python -m pip_audit -r requirements-dev.txt --format=text --progress-spinner=off
```

For machine-readable output when a future reporting consumer is deliberately introduced:

```bash
python -m pip_audit -r requirements-dev.txt --format=json --progress-spinner=off
```

Use one input file, `requirements-dev.txt`, because it recursively includes the runtime manifest. Do not add `--no-deps`: transitive dependencies are part of the effective environment and must be audited. Do not use `--fix` in CI; automatic package mutation would make review and compatibility evidence less predictable.

**CLI compatibility note:** the official v2.10.1 usage reference lists requirements-file, format, ignore, lock, path, and hash-related options but does not list `--strict`. Do not copy the older `--strict` proposal from preliminary notes into the implementation.

### 4.2 What the result means

pip-audit compares resolved Python distributions against vulnerability advisories from supported sources such as PyPI JSON/OSV. It detects known advisories for identified package versions. It is not:

- a static analyzer for application source;
- a malware or package-intent detector;
- a guarantee that an advisory is exploitable in this application;
- a scanner for OS packages installed in the container image;
- a substitute for an SBOM, signing, or provenance process.

The audit may resolve/install packages into an isolated CI environment. Only use trusted package indexes and pinned scanner versions. Do not execute arbitrary package build hooks from untrusted sources as part of a secret-bearing or privileged job.

### 4.3 Version ranges and reproducibility

The current manifests express compatibility ranges, not a complete resolved dependency lock. Therefore:

1. Audit the current requirements input on every relevant PR and push.
2. Run a scheduled audit at least weekly to detect newly published advisories affecting the versions currently resolved.
3. Record the interpreter version and scanner version with the job metadata.
4. In a separate dependency-management change, decide whether to commit a lockfile or hash-pinned compiled requirements. Do not add one implicitly as part of scanner implementation.
5. If a lockfile is later adopted, use the pip-audit lockfile support that matches the chosen format and verify the resolved graph is the same graph used by CI/runtime installation.

### 4.4 Failure and vulnerability policy

- **Known vulnerability found:** fail the audit job by default, regardless of whether an automatic fix is available.
- **No fix available / incompatible upgrade:** keep the finding open. Record the advisory ID, package, affected resolved version, fixed version if known, reachability/usage assessment, mitigations, owner, and target remediation date.
- **Temporary exception:** only through an explicit Project Owner-approved, time-bounded exception. Recommended maximum initial duration: 30 days, followed by reassessment. The exception must name the exact advisory ID and package/version scope and must not blanket-ignore a package.
- **Expired or missing exception metadata:** fail closed.
- **Scanner/network/index/resolution failure:** fail the job or report a clearly visible blocked state; never translate an audit execution error into “no vulnerabilities”.
- **Suppression:** use a specific advisory ID only after documented approval; no broad wildcard, package-wide, or permanent ignore. Do not use `--ignore-vuln` as a shortcut to green CI.
- **Automatic remediation:** not performed by the scanner job. Upgrade through a normal reviewed dependency PR, then re-run the complete quality and integration suite.

pip-audit reports advisory identifiers and affected package versions; the CI gate should not pretend that a single CVSS number is always available or directly comparable across all advisory sources. Triage severity with the advisory/vendor metadata where present, assess application reachability and impact, but keep known unexcepted vulnerabilities blocking.

## 5. Secret Scanning and Gitleaks Comparison

### 5.1 Repository-native capability

The repository is public. GitHub documents automatic secret scanning for supported patterns in public repositories, and GitHub Secret Scanning can inspect repository history. However, the current repository's specific Security and Analysis setting, alert configuration, custom pattern configuration, and push-protection state were **not inspected** for this assignment.

Project Owner action before implementation:

1. Open repository **Settings → Security → Code security and analysis**.
2. Verify Secret Scanning and any available alert features are active.
3. Verify whether push protection is available and enabled.
4. Decide whether custom patterns are needed for project-specific synthetic formats.
5. Confirm alert recipients and a response owner.

Do not infer that push protection is enabled because the repository is public. GitHub documentation says some security features, including repository push protection, are not enabled by default.

### 5.2 Scanner comparison

| Option | Strengths | Constraints / risks | Design position |
|---|---|---|---|
| GitHub Secret Scanning | Native GitHub alerts; supported provider patterns; scans history; integrated developer experience; no extra scanner binary in CI | Pattern coverage is platform-defined; repository settings and push-protection state must be checked; custom pattern behavior/availability must be verified | **Enable/verify as first layer** |
| Gitleaks CLI | Open-source MIT license; pattern and entropy rules; Git-history and commit-range support; redaction support; simple standalone CLI | Upstream currently calls the project feature-complete and says new features are no longer being merged, with future releases focused on security fixes; false positives require governance | **Preferred additive CLI candidate, subject to maintenance review** |
| TruffleHog CLI | Large detector ecosystem; optional verification against provider APIs; git history scanning; active development | AGPL-3.0 license; provider verification can send candidate credentials to external services; more operational/legal review; avoid verification on untrusted PR content | Optional deep audit / incident-response alternative, not the initial PR gate |
| Custom regular-expression job | Fully tailored to a small project | Easy to miss token formats, expensive to maintain, lacks mature fingerprinting/reporting | Not recommended as the only control |

**Decision:** use GitHub native scanning as the first layer after verifying repository settings. Add Gitleaks CLI as the preferred additional automation candidate because it supplies an independently configurable commit-range/history scan and redacted output. The Gitleaks maintenance status is a real trade-off, not a footnote: review upstream releases and security advisories before every version update and at least annually. If upstream support becomes inadequate, assess Betterleaks or TruffleHog through a separate license, workflow, and data-handling review.

Do not select the Gitleaks GitHub Action as the default integration. A standalone, checksum-verified CLI avoids an unnecessary third-party PR-comment action and its extra token/API permissions. If an Action is proposed later, review its exact source, immutable full-SHA pin, runtime compatibility, permissions, and licensing first.

### 5.3 PR, push, history, and scheduled behavior

| Event | Required scan range | Expected behavior |
|---|---|---|
| Pull request | PR base SHA to checked-out PR merge SHA (the default `pull_request` checkout) | Scan commits introduced by the PR; fail on any unapproved secret finding. |
| Push | Event `before` SHA to `after` SHA | Scan commits introduced by the push. If the before SHA is all zeroes (new branch) or unavailable, fall back to full-history scan. |
| Manual dispatch | All reachable repository refs/history | Full audit on demand. |
| Weekly schedule | All reachable repository refs/history | Detect historic secrets that were not previously reported or whose patterns have since been added. |
| Initial adoption | All reachable repository refs/history | Establish a baseline; findings must be triaged, not silently accepted. |

For GitHub Actions checkout, set `fetch-depth: 0` for the Gitleaks job so the base and target commit history is available. A shallow clone can make a legitimate range scan impossible. The scanner must verify that both SHAs exist before declaring a range clean.

Use Gitleaks Git mode with `--redact`; examples:

```bash
# PR: BASE_SHA is the PR base; HEAD_SHA is the checked-out pull_request merge commit.
gitleaks git --redact --log-opts="${BASE_SHA}..${HEAD_SHA}" .

# Push: BEFORE_SHA and AFTER_SHA come from the push event.
gitleaks git --redact --log-opts="${BEFORE_SHA}..${AFTER_SHA}" .

# New branch, manual run, weekly full-history audit, or initial baseline.
gitleaks git --redact --log-opts="--all" .
```

**Git-range limitation:** Gitleaks Git mode scans Git log patches (`git log -p`), so a PR/push range primarily checks content introduced by commits in that range. It is not a substitute for an initial and recurring all-history scan: a secret that predates the range and is not re-added in the PR may not appear in that range output. The initial adoption baseline and scheduled/manual `--all` scans are therefore mandatory, not optional. Keep a documented baseline result and triage historic findings before treating the control as operational.

Do not report success if a base/target commit is missing. Retry an explicit read-only fetch if the event permits it; otherwise fail/mark the job blocked for maintainer investigation. Do not widen a failed PR range to an unrelated branch and then call it a valid PR scan.

For force pushes, the before SHA may not be an ancestor of the new target. Git's commit-range semantics still identify commits reachable from the new target but not reachable from the old target; if the old object is unavailable, use a full-history fallback. Do not skip the scan.

### 5.4 Fork pull-request safety

- Use `pull_request`, never `pull_request_target`, for untrusted fork code.
- Set workflow and job permissions to `contents: read` only.
- Pass no deployment, package-publish, cloud, or repository secrets to the scanner job.
- Do not run repository scripts, install dependencies from the PR, or execute application code in the secret-scanning job.
- Scan the checked-out Git commit graph only.
- Do not comment on PRs, create issues, or upload reports with broader token permissions.
- If a fork event cannot provide the required base/head object without additional privileges, fail closed and require a safe maintainer-assisted fetch procedure. Do not elevate permissions to make the scan green.
- First-time contributor workflow approval requirements are a GitHub repository setting and should be documented for maintainers.

### 5.5 False positives, safe output, and remediation

The current test suite includes synthetic credential-like values for redaction tests. An actual scanner run may identify these or disposable example configuration as false positives; this design does not claim that any specific finding has been observed.

False-positive procedure:

1. Confirm the value is synthetic and not present in any external system.
2. Prefer rewriting the fixture to a format that still tests redaction without matching a high-confidence secret detector, provided the regression assertion remains meaningful.
3. If a suppressing rule is necessary, use the narrowest exact fingerprint, path, rule, or literal match available in the pinned Gitleaks configuration.
4. Include a reason, owner, ticket/reference, and review/expiry date in the allowlist entry.
5. Never allowlist the entire `tests/`, `.env.example`, `.env.*`, or a broad rule simply to silence the scanner.
6. Revisit exceptions when detector rules or fixtures change.

Output handling:

- Use `--redact` for every Gitleaks CI invocation.
- Do not use verbose/debug output on secret-bearing paths.
- Do not echo candidate values in shell diagnostics or PR comments.
- Do not upload raw Gitleaks JSON/SARIF/CSV reports by default. If a later audit needs artifacts, sanitize them first and use a short retention period (recommended maximum 7 days) with access limited to maintainers.
- Store only detector identifier, file path/commit, fingerprint, and redacted status in routine reporting.

Actual-secret remediation:

1. Treat the finding as a real exposure until verified otherwise.
2. Revoke or rotate the credential immediately with its issuing provider; removing the line from the current tree is insufficient.
3. Check provider audit/activity logs for misuse and assess blast radius.
4. Remove the secret from active code/config and move it to an approved secret store or environment mechanism.
5. Decide whether history rewriting is needed only after revocation and coordination; rewriting history does not replace rotation.
6. Notify the Owner/maintainer and record the incident without reproducing the secret in a ticket, commit, or chat.
7. Re-run secret scanning over all relevant refs/history and verify the credential is invalid.

## 6. Bandit Technical Design

### 6.1 Target and scope

**Recommendation: adopt Bandit for Python AST-based static security analysis.**

Initial production-code targets:

- `backend/app`
- `backend/migrations`

Do not recursively scan the repository root as the initial gate. That would include tests, generated files, virtual environments, and documentation examples. The tests remain covered by pytest/Ruff/mypy; Bandit should focus first on executable application/migration code.

### 6.2 Severity and confidence

Initial blocking thresholds:

- Severity: **Medium or higher**
- Confidence: **Medium or higher**

This provides a practical first gate while avoiding low-confidence noise from a small foundation codebase. Findings below these thresholds may still be reviewed during periodic/manual audit; they must not be described as impossible or harmless.

Proposed future command:

```bash
python -m bandit -c pyproject.toml -r backend/app backend/migrations \
  --severity-level medium \
  --confidence-level medium
```

The current `pyproject.toml` has Ruff/mypy settings but no `[tool.bandit]` block. A future implementation must add the Bandit configuration before using the explicit `-c pyproject.toml` command. Proposed minimum configuration:

```toml
[tool.bandit]
exclude_dirs = ["tests", ".venv", "venv", "build", "dist"]
```

The command's explicit target paths remain the primary scope restriction; exclude entries are defence in depth.

### 6.3 False-positive management

- Prefer correcting the code or using a safer API over suppression.
- For a genuine false positive, use a line-level `# nosec Bxxx` with the exact Bandit test ID and an adjacent rationale/reference.
- Keep suppressions specific; a bare `# nosec` or repository-wide skip list is not acceptable without Owner-approved documented justification.
- Periodically enumerate suppressions and verify that the original condition still applies.
- Do not use `--exit-zero` in CI; it forces a successful exit even when findings exist and defeats the gate.
- Do not add a broad test-directory exclusion as a substitute for selecting the correct production targets.

Bandit parses Python source into an AST and executes plugin checks. It does not run the application, prove exploitability, audit dependencies, or analyze non-Python code.

## 7. Proposed GitHub Actions Architecture

### 7.1 Workflow separation

Create a new future workflow:

`.github/workflows/security.yml`

Do not edit `.github/workflows/ci.yml`. Use independent jobs so security checks run in parallel with existing CI and do not share the PostgreSQL service or Compose lifecycle.

| Job | Purpose | Dependencies | Gate |
|---|---|---|---|
| `secret-scan` | Gitleaks PR/push range and full-history audit | Gitleaks pinned CLI; full Git history | Any unapproved finding or incomplete scan fails |
| `dependency-audit` | pip-audit against dev + runtime graph | Python 3.12; exact pinned pip-audit | Any unexcepted known advisory or audit execution error fails |
| `bandit` | Python AST security checks | Python 3.12; exact pinned Bandit | Medium+ severity and Medium+ confidence finding fails |

All jobs should be independent and use short-lived GitHub-hosted runners. No scanner job needs PostgreSQL, Docker Compose, application secrets, write permissions, or access to production systems.

### 7.2 Triggers

Proposed trigger coverage:

```yaml
on:
  pull_request:
    branches:
      - main
      - chore/stage-0-governance-and-docs
    types: [opened, synchronize, reopened, ready_for_review]
  push:
    branches:
      - main
      - chore/stage-0-governance-and-docs
      - "feat/**"
  workflow_dispatch:
  schedule:
    - cron: "17 3 * * 1"
```

- PR and push checks gate proposed changes.
- Manual dispatch runs the full-history secret scan and the current dependency/SAST checks.
- Weekly schedule is primarily for dependency advisories and a full-history secret scan.
- GitHub scheduled workflows run from the default branch; the workflow must be integrated into that branch before scheduled executions are expected. Public repository schedules can be disabled after prolonged inactivity (documented GitHub behavior: 60 days without repository activity). Keep the cron away from the top of the hour to reduce queue contention.
- If project branch policy changes, update this proposed target list in the implementation PR; do not silently leave the canonical branch outside the PR filter.

### 7.3 Permissions and third-party action safety

Minimum workflow permissions:

```yaml
permissions:
  contents: read
```

Do not add `pull-requests: write`, `issues: write`, `security-events: write`, or `actions: write` for this design. Do not upload SARIF to GitHub Code Scanning unless a separate Owner-approved design justifies the additional permission and data handling.

Use third-party GitHub Actions only when necessary. Pin each action to a verified full-length commit SHA, not a mutable branch or tag, and review the pinned source. The existing canonical CI already follows this approach for checkout and setup-python.

For checkout:
- Use `fetch-depth: 0` in the secret-scan job only.
- Use `persist-credentials: false` where no later authenticated Git operation is required.
- Do not use privileged event contexts for fork PR scanning.
- Keep the Python scanner jobs on the normal read-only PR event.

### 7.4 Trusted scanner policy and proposed workflow configuration (design skeleton)

The code under test on a pull request is untrusted input, including scanner configuration and suppression metadata. Do not allow a PR to make its own security check pass simply by weakening the policy it is being checked against.

- Keep the security workflow, pinned tool versions, blocking thresholds, and authoritative allowlists under protected review. Require a designated maintainer/Owner review for changes to `.github/workflows/security.yml`, scanner configuration, tool manifests, and allowlists (for example through a repository `CODEOWNERS` policy and required review rules).
- For PR scans, load authoritative Gitleaks/Bandit policy from the trusted base revision, or otherwise ensure that policy-changing files cannot merge without an independent approval. Scan the PR source tree, but do not silently trust a PR-modified allowlist, Bandit `skips` setting, or threshold.
- Treat inline `# nosec` and `gitleaks:allow` directives as suppressions subject to the same review and audit process. Keep exact Bandit test IDs and narrow secret fingerprints/rules; periodically enumerate suppressions.
- Keep scanner thresholds as explicit workflow command-line flags where supported. A policy/configuration change should trigger a separate security-policy review, not be approved solely by the green result generated from that same change.


This is a design skeleton for a separate implementation task. It is not a committed workflow and intentionally omits the exact Gitleaks archive-install/checksum step, which must be verified against the selected release asset before implementation.

```yaml
name: UG-SafeTrack Security

on:
  pull_request:
    branches: [main, chore/stage-0-governance-and-docs]
    types: [opened, synchronize, reopened, ready_for_review]
  push:
    branches: [main, chore/stage-0-governance-and-docs, "feat/**"]
  workflow_dispatch:
  schedule:
    - cron: "17 3 * * 1"

permissions:
  contents: read

jobs:
  dependency-audit:
    runs-on: ubuntu-latest
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@<VERIFIED_FULL_COMMIT_SHA>
        with:
          persist-credentials: false
      - uses: actions/setup-python@<VERIFIED_FULL_COMMIT_SHA>
        with:
          python-version: "3.12"
      - name: Install pinned audit tool
        run: python -m pip install --disable-pip-version-check "pip-audit==2.10.1"
      - name: Audit runtime and development dependency graph
        run: python -m pip_audit -r requirements-dev.txt --format=text --progress-spinner=off

  bandit:
    runs-on: ubuntu-latest
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@<VERIFIED_FULL_COMMIT_SHA>
        with:
          persist-credentials: false
      - uses: actions/setup-python@<VERIFIED_FULL_COMMIT_SHA>
        with:
          python-version: "3.12"
      - name: Install pinned Bandit
        run: python -m pip install --disable-pip-version-check "bandit==1.9.4"
      - name: Scan backend application and migrations
        run: >-
          python -m bandit -c pyproject.toml -r backend/app backend/migrations
          --severity-level medium --confidence-level medium

  secret-scan:
    runs-on: ubuntu-latest
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@<VERIFIED_FULL_COMMIT_SHA>
        with:
          fetch-depth: 0
          persist-credentials: false
      - name: Install pinned Gitleaks CLI
        run: |
          # Download only the reviewed v8.30.1 official release asset.
          # Verify its published checksum/signature before installing.
          # Do not execute scripts from the checked-out repository.
          echo "Install and verify Gitleaks v8.30.1 here."
      - name: Scan event commit range or full history
        shell: bash
        env:
          EVENT_NAME: ${{ github.event_name }}
          BEFORE_SHA: ${{ github.event.before }}
          PR_BASE_SHA: ${{ github.event.pull_request.base.sha }}
          AFTER_SHA: ${{ github.sha }}
        run: |
          set -euo pipefail
          case "$EVENT_NAME" in
            pull_request)
              BASE_SHA="$PR_BASE_SHA"
              HEAD_SHA="$AFTER_SHA"
              ;;
            push)
              if [[ -z "$BEFORE_SHA" || "$BEFORE_SHA" =~ ^0+$ ]]; then
                gitleaks git --redact --log-opts="--all" .
                exit 0
              fi
              BASE_SHA="$BEFORE_SHA"
              HEAD_SHA="$AFTER_SHA"
              ;;
            workflow_dispatch|schedule)
              gitleaks git --redact --log-opts="--all" .
              exit 0
              ;;
            *)
              echo "Unsupported event for secret scan" >&2
              exit 1
              ;;
          esac
          git cat-file -e "${BASE_SHA}^{commit}"
          git cat-file -e "${HEAD_SHA}^{commit}"
          gitleaks git --redact --log-opts="${BASE_SHA}..${HEAD_SHA}" .
```

Before the implementation PR is opened, replace the action placeholders with verified full commit SHAs and the Gitleaks installation placeholder with a pinned release download plus checksum/signature verification. This design skeleton is not directly copy/paste runnable until those release-specific values are verified. The installed Gitleaks version must be asserted in the job log.

**Fork note:** the PR checkout above uses the GitHub `pull_request` event's merge checkout; confirm in the implementation PR that the base and merge objects are available with `fetch-depth: 0` for same-repository and fork PRs. If either commit object is missing, fail closed rather than skip the scan or change to `pull_request_target`.

## 8. Failure, Warning, and Exception Policies

| Control | Blocking condition | Non-blocking / informational | Execution error |
|---|---|---|---|
| GitHub/Gitleaks secrets | Any real secret or unapproved detector finding in the scanned range/history | Only a documented exact false-positive exception | Fail/blocked; never pass on incomplete history |
| pip-audit | Any known advisory without an approved, unexpired exception | Informational audit metadata | Fail/blocked on resolver, index, or service error |
| Bandit | Medium+ severity and Medium+ confidence | Lower-threshold findings may be reviewed in manual audit | Fail on tool/config/runtime errors |

A scanner finding and a scanner execution failure are different states. The implementation must preserve that distinction in job names and reports; neither may be converted into a successful scan.

### 8.1 Exception record minimum fields

Any temporary exception must contain:

- control and finding identifier (secret fingerprint/rule ID or advisory ID);
- exact file/package and version scope;
- reason for false-positive classification or temporary acceptance;
- evidence supporting the decision, without copying a secret;
- application reachability/impact and mitigation where relevant;
- approving Project Owner;
- responsible remediation owner;
- created date, expiry date, and next review date;
- linked issue/PR tracking remediation.

Exceptions expire. A renewed exception requires fresh review; it is not automatic.

## 9. False Positive and Secret Remediation Procedures

### 9.1 Secret scanner false positives

1. Do not paste the detected value into a PR comment, terminal output, issue, or report.
2. Determine whether it is synthetic, an example, or a real credential.
3. If synthetic, first consider modifying the fixture to retain the test purpose without matching the detector.
4. If suppression is necessary, add only a narrow allowlist with documented reason, owner, ticket, and expiry.
5. Validate that the suppression does not hide other files or token classes.
6. Record scanner version and allowlist change in the implementation PR.

### 9.2 pip-audit false positives / disputed advisories

Do not suppress an advisory solely because the package is not directly imported. Review transitive resolution, runtime path, affected version, advisory metadata, and whether a fixed release exists. An advisory that appears unreachable can be proposed for a time-bound Owner-approved exception with evidence; the default remains blocking.

### 9.3 Bandit false positives

Review the exact plugin test ID, line, data flow, and runtime context. Prefer code changes. A line-level `# nosec Bxxx` must contain an explanation and link to a review record. Re-run Bandit after suppression to show that the intended finding alone is handled.

### 9.4 Confirmed secret exposure

Rotate/revoke first. Then investigate use, remove the credential from source and configuration, coordinate any history cleanup, and run an all-history scan. A history rewrite alone does not invalidate a leaked credential. Never publish the value in remediation evidence.

## 10. Dependency and Tool Version Management

### 10.1 Reviewed tool versions

Versions listed below were the latest versions shown by the official release pages checked on 2026-12-16. Verify the release page again when implementing; do not assume a version remains latest.

| Tool | Reviewed version | License | Role |
|---|---:|---|---|
| Bandit | 1.9.4 | Apache-2.0 | Python AST SAST |
| pip-audit | 2.10.1 | Apache-2.0 | Known Python dependency advisories |
| Gitleaks CLI | 8.30.1 | MIT | Secret-pattern and Git-history scanning |
| TruffleHog (comparison only) | 3.100.1 | AGPL-3.0 | Optional deep secret detection/verification |

Gitleaks upstream currently describes the project as feature-complete: new features are no longer being merged and future releases are focused on security patches. This does not mean the current release is unusable, but it does create a maintenance and long-term selection risk. Reassess the project's release/security activity at least annually and before major upgrades.

TruffleHog has a more active development posture and provider verification, but its AGPL-3.0 license and external verification behavior require additional legal and data-flow review. Do not run live verification against secrets supplied by an untrusted fork PR. If evaluated, use non-verifying mode for untrusted content and approve any provider API verification separately.

### 10.2 Pinning policy

- Pin Bandit and pip-audit to exact versions in a dedicated future security-tool manifest (for example, `requirements-security.txt`), not broad version ranges.
- For reproducible tool environments, also pin/hash the transitive tool dependency graph after selecting the supported resolver. Exact top-level versions alone do not fully lock transitive dependencies.
- Pin Gitleaks to an exact official release; verify published checksums/signatures before installing. Do not download a mutable `latest` binary in CI.
- Pin every third-party GitHub Action to a full commit SHA and review updates.
- Update tool versions through normal reviewed PRs. Run scanner fixture tests and the existing platform quality gates after updates.
- Log Python, tool, and scanner versions but never log secrets.
- Never run automated `pip-audit --fix` in the security gate.

## 11. Security Testing and Validation Plan

All scanner validation must use disposable synthetic fixtures and isolated working directories. Never use a real credential to test detection. Do not add intentionally vulnerable dependencies or fake secrets to the production branch merely to prove a job fails.

| Test ID | Validation | Expected result |
|---|---|---|
| SEC-01 | Clean repository / benign fixture | Secret scan exits cleanly; no broad allowlist is needed. |
| SEC-02 | Synthetic canary string in temporary file and temporary Git commit | Gitleaks detects it; console/report output is redacted. |
| SEC-03 | Synthetic canary in a historical commit, then removed from current tree | Full-history scan still detects it. |
| SEC-04 | PR base/head range contains a synthetic canary | PR secret job fails; no token value is printed. |
| SEC-05 | New branch push with zero before-SHA | Scanner falls back to full-history scan. |
| SEC-06 | Missing base/head commit object | Job fails/blocks; no false clean result. |
| SEC-07 | Fork PR with read-only token and no repository secrets | Scanner runs without elevated permissions; no `pull_request_target`. |
| SEC-08 | A benign fixture covered by a narrowly scoped, approved allowlist | Only the exact exception is ignored; adjacent canary remains detectable. |
| SEC-09 | Disposable requirements input with a known advisory | pip-audit exits non-zero and surfaces the advisory ID. |
| SEC-10 | Clean resolved dependency input | pip-audit completes with no known vulnerability. |
| SEC-11 | Advisory service or resolver unavailable | Job fails/blocks, not pass. |
| SEC-12 | Harmless Bandit test fixture that triggers a known rule | Bandit detects the configured rule and exits non-zero. |
| SEC-13 | Production target scan on the canonical application/migration paths | No unapproved Medium+ severity / Medium+ confidence finding. |
| SEC-14 | Manual workflow dispatch | Full-history secret scan runs; other scanners audit the current checkout. |
| SEC-15 | Weekly schedule after workflow is integrated into default branch | Weekly run occurs and reports exact tool versions. |
| SEC-16 | Existing platform workflow on the same commit | Ruff, mypy, PostgreSQL tests, Compose, health/readiness, and teardown remain unchanged and pass. |

Acceptance evidence must capture the exact commit SHA, workflow run URL, job conclusion, Python/tool versions, advisory IDs/rule IDs, and redacted finding metadata. Do not attach raw reports containing detected secret material.

## 12. Implementation Sequence and Acceptance Criteria

The sequence below follows the Project Owner's requested priority. It separates policy selection from workflow wiring so that the implementation PR does not have to invent exception authority, scanner scope, or blocking thresholds while introducing CI. Each stage is a separate acceptance gate within the future implementation task; this design document does not execute them.

### Step 1 — Establish secret scanning

**Work:** Verify GitHub Secret Scanning and available push protection; select the additive CLI approach (Gitleaks or an approved alternative); establish the initial all-history baseline; define PR/push range scans and the recurring full-history audit. Confirm who receives alerts and who owns response.

**Dependencies:** Project Owner access to repository security settings; current scanner maintenance/license review; a safe redaction and secret-rotation process.

**Acceptance:**
- Secret Scanning and push-protection availability/state are recorded separately with evidence.
- Alert recipients and incident-response owner are identified.
- An initial all-history scan is completed with redacted output and all findings triaged.
- Real credentials are revoked/rotated before considering history cleanup.
- PR, push, new-branch, and full-history scan semantics are documented; incomplete history cannot be reported as clean.
- Scanner configuration and allowlists are protected from unreviewed PR changes.

### Step 2 — Establish dependency vulnerability auditing

**Work:** Adopt pip-audit against `requirements-dev.txt`, which recursively includes `backend/requirements.txt`. Pin the exact audit-tool version, run it for PR/push changes, and schedule a weekly advisory re-audit.

**Dependencies:** Approved tool pin and package-index policy; explicit exception authority; trusted runner with no unnecessary secrets.

**Acceptance:**
- Runtime and development dependency requirements are audited as one resolved graph.
- The run records Python, pip-audit, package-index/service, and resolved-package context needed for triage.
- A controlled vulnerable dependency fixture fails; a clean fixture passes.
- Resolver, index, and advisory-service errors fail or show an explicit blocked state.
- No `--fix`, package-wide ignore, or unapproved `--ignore-vuln` is used.
- Unfixable/incompatible vulnerabilities remain open unless a specific, time-bounded Project Owner-approved exception exists.

### Step 3 — Establish Python static security analysis

**Work:** Adopt Bandit for `backend/app` and `backend/migrations`; use Medium-or-higher severity and Medium-or-higher confidence as the initial blocking threshold. Define narrowly scoped suppression review.

**Dependencies:** Exact Bandit pin; trusted/protected Bandit configuration; an approved false-positive and suppression process.

**Acceptance:**
- The scan targets only the designated application and migration paths.
- A controlled Bandit fixture proves that a qualifying finding fails the gate.
- No `--exit-zero`, broad test exclusion, bare `# nosec`, or unrestricted skip list is used.
- Every accepted `# nosec Bxxx` entry has an explanation, owner, review reference, and expiry/review date.
- Changes to Bandit policy/configuration require independent maintainer/Owner approval.

### Step 4 — Integrate checks into GitHub Actions

**Work:** Add a separate `.github/workflows/security.yml` with independent secret-scan, dependency-audit, and Bandit jobs. Include PR, push, manual, and weekly schedule behavior. Keep the existing `.github/workflows/ci.yml` unchanged.

**Dependencies:** Steps 1–3 accepted; action SHAs and scanner release/checksum verified; fork-PR trust boundary confirmed.

**Acceptance:**
- Workflow and job permissions are read-only (`contents: read`) unless a separately approved use case requires more.
- Third-party Actions are pinned to reviewed full commit SHAs; Gitleaks binary provenance/checksum is verified.
- Fork PRs use `pull_request`, never `pull_request_target`; scanner jobs receive no repository/application secrets and do not execute PR scripts.
- The secret job obtains sufficient Git history and fails closed when required commit objects are missing.
- Security jobs run independently of PostgreSQL and Docker Compose services.
- Workflow policy, tool pins, and allowlists cannot be weakened by an unreviewed PR.

### Step 5 — Validate with controlled fixtures

**Work:** Run the SEC-01–SEC-16 test matrix in isolated temporary repositories/environments using synthetic canaries and disposable vulnerable-package fixtures. Do not commit test secrets or intentionally vulnerable dependencies to the project branch.

**Dependencies:** Workflow integrated on a test branch; synthetic fixtures prepared; no live credentials; isolated runner/repository.

**Acceptance:**
- Secret detection, range/history behavior, zero-before-SHA fallback, missing-object failure, fork restrictions, redaction, and narrow allowlists behave as specified.
- pip-audit detects the controlled advisory and fails on resolver/index errors.
- Bandit detects the qualifying synthetic rule and applies thresholds/suppressions as specified.
- Manual and weekly scheduled workflow paths are exercised (weekly schedule may be validated through a manual run plus a later observed scheduled run).
- The exact security-workflow PR head also passes the unchanged platform CI: Ruff format/lint, mypy, PostgreSQL-backed pytest, Compose configuration/build/start, `/health`, `/ready`, and teardown.
- Test evidence records exact commit/run URLs and tool versions without raw secret values.

### Step 6 — Establish security reporting and remediation

**Work:** Publish the operational process for finding triage, ownership, response SLAs, secret rotation, dependency remediation, time-bounded exceptions, Bandit suppression review, and tool-version maintenance.

**Dependencies:** Initial scanner results and Project Owner approval of authority, expiry, and reporting ownership.

**Acceptance:**
- Every blocking finding has an owner, status, and remediation ticket/reference.
- Secret values are never copied into reports, artifacts, comments, or tickets.
- Dependency exceptions identify the exact advisory/package/version, mitigation, approver, owner, expiry, and review date.
- Bandit suppressions and secret allowlists are periodically enumerated and revalidated.
- Weekly audit evidence and tool versions are retained in an access-controlled, redacted form.
- A finding is not considered remediated merely because it was suppressed or removed from the current tree; confirmed credentials are revoked/rotated and relevant history is re-scanned.

## 13. Risks, Limitations, and Outstanding Decisions

| Risk / decision | Current state | Required handling |
|---|---|---|
| GitHub Secret Scanning and push protection | Actual repository settings NOT VERIFIED | Owner verifies feature availability, enablement, and alert ownership. |
| Gitleaks future maintenance | Upstream says feature-complete; future releases are security-focused | Adopt only after release review; reassess periodically and evaluate alternatives if security maintenance stalls. |
| Python dependency reproducibility | Version ranges; no lockfile | Plan lock/hash strategy separately; report resolved versions for each audit. |
| Secret false positives | Synthetic test/example values exist; no scan performed | Validate with fixtures; exact exceptions only. |
| Root `.gitignore` coverage | `.env` ignored, broad `.env.*` pattern absent | Separate hardening change; Docker ignore is not Git ignore. |
| Fork PR history | Requires correct merge/base objects | Use read-only `pull_request`, full history, fail closed if objects unavailable. |
| Security report leakage | Scanner output can include matched text | Redact; avoid raw artifacts and PR comments. |
| Docker / OS vulnerability coverage | Not covered by Bandit, pip-audit, or Gitleaks | Consider a separate image/OS scanner design (e.g. Trivy) later. |
| Runtime/DAST coverage | Not provided by these scanners | Add only when relevant API/business functionality exists and is authorized. |
| GitHub schedules | Run from default branch; may be delayed or disabled after long inactivity | Keep the workflow on default branch after integration and monitor scheduled runs. |
| External tool licensing | Bandit/pip-audit Apache-2.0; Gitleaks MIT; TruffleHog AGPL-3.0 | Recheck licenses on version changes; no project license is selected by this design. |
| Tool version freshness | Versions are a snapshot from 2026-12-16 | Re-verify latest release/security advisory before implementation. |

Outstanding approvals/decisions:
- Project Owner must confirm GitHub Secret Scanning and push-protection settings.
- Engineering Manager / Owner must approve final scanner selection and blocking thresholds.
- Owner must approve exception authority and expiry policy.
- Owner/maintainer must select dependency lockfile strategy in a separate task.
- Gitleaks maintenance risk and the TruffleHog/Betterleaks alternatives require periodic reassessment.
- A future container/image vulnerability scanner is a separate control decision.
- No ADR or Open Decision is accepted by this document.

## 14. Official Technical References

Official sources and latest-release endpoints re-verified on **2026-12-17**. Release versions below are snapshots and must be re-verified again before implementation.

### Bandit

1. [Bandit releases](https://github.com/PyCQA/bandit/releases/latest) — latest release page checked; version 1.9.4.
2. [Bandit command-line reference](https://bandit.readthedocs.io/en/latest/man/bandit.html) — recursive scan, severity/confidence thresholds, configuration flags, output/exit behavior.
3. [Bandit configuration](https://bandit.readthedocs.io/en/latest/config.html) — INI/YAML/TOML configuration and `pyproject.toml` support.
4. [Bandit license](https://github.com/PyCQA/bandit/blob/main/LICENSE) — Apache-2.0.

### pip-audit

5. [pip-audit releases](https://github.com/pypa/pip-audit/releases/latest) — latest release page checked; version 2.10.1.
6. [pip-audit usage](https://github.com/pypa/pip-audit#usage) — requirements inputs, output formats, options, and exit behavior.
7. [pip-audit security model](https://github.com/pypa/pip-audit#security-model) — advisory-audit scope and package-installation security considerations.
8. [pip-audit license](https://github.com/pypa/pip-audit/blob/main/LICENSE) — Apache-2.0.

### GitHub Secret Scanning and Actions

9. [About secret scanning](https://docs.github.com/en/code-security/concepts/secret-security/secret-scanning) — supported secret patterns and repository/history coverage.
10. [Enabling secret scanning](https://docs.github.com/en/code-security/how-tos/secure-your-secrets/detect-secret-leaks/enable-secret-scanning) — public repository feature behavior and enablement.
11. [Managing security and analysis settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-security-and-analysis-settings-for-your-repository) — feature availability and push-protection configuration.
12. [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) — least privilege, full-SHA pinning, and third-party action review.
13. [Securely using pull_request_target](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target) — risks of privileged workflows with untrusted pull-request content.
14. [Events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) — `pull_request`, `push`, schedule semantics, and default-branch behavior.
15. [actions/checkout](https://github.com/actions/checkout) — full-history checkout via `fetch-depth: 0`; verify the selected commit SHA before implementation.

### Gitleaks and TruffleHog

16. [Gitleaks project](https://github.com/gitleaks/gitleaks) — detection capabilities and upstream maintenance statement (feature-complete; future releases focused on security fixes).
17. [Gitleaks releases](https://github.com/gitleaks/gitleaks/releases/latest) — latest release page checked; version 8.30.1.
18. [Gitleaks CLI](https://github.com/gitleaks/gitleaks#usage) — Git, directory, and stdin scan behavior.
19. [Gitleaks license](https://github.com/gitleaks/gitleaks/blob/master/LICENSE) — MIT.
20. [Gitleaks Action](https://github.com/gitleaks/gitleaks-action) — action-specific runtime, token/comment, and licensing considerations; not selected as the default integration.
21. [TruffleHog project](https://github.com/trufflesecurity/trufflehog) — detector and verification behavior.
22. [TruffleHog releases](https://github.com/trufflesecurity/trufflehog/releases/latest) — latest release page checked; version 3.100.1.
23. [TruffleHog license](https://github.com/trufflesecurity/trufflehog/blob/main/LICENSE) — AGPL-3.0.

---

## GPT-01 Implementation Boundary and Handoff

- This branch contains this design document only.
- No workflow, dependency, application, test, Docker, migration, configuration, ADR, or Owner decision file is changed.
- No scanner was installed or executed by GPT-01 in this task.
- No finding count, “zero secrets”, or “no vulnerabilities” claim is made.
- The next implementation task must reference this document and obtain explicit implementation authorization.
- The Draft PR must remain unmerged pending Engineering Manager review, Project Owner acceptance, and independent QA as appropriate.
