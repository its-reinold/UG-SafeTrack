# UG-SafeTrack Security CI — Implementation Report

**Task:** UGST-GPT01-SECURITY-CI-IMPLEMENTATION-010  
**Status:** Implemented in this branch; GitHub Actions evidence is recorded after the workflow actually executes.  
**Scope:** Additive security automation; the existing platform CI and application behavior are not changed.

## 1. Implemented controls

| Control | Implementation | Blocking policy |
|---|---|---|
| Secret scanning | Gitleaks CLI 8.30.1, checksum-verified Linux x64 release archive | Any finding blocks unless its exact fingerprint has an active Project Owner-approved exception. |
| Dependency audit | pip-audit 2.10.1 against requirements-dev.txt | Any unexcepted advisory blocks; resolver, index, network, parse, or tool failures block. |
| Python SAST | Bandit 1.9.4 over backend/app/ and backend/migrations/ | Medium-or-higher severity and Medium-or-higher confidence findings block. |

The dependency audit reads requirements-dev.txt, which recursively includes backend/requirements.txt. pip-audit resolves and audits the combined runtime and development dependency graph, including transitive dependencies. CI does not use --no-deps, --fix, --ignore-vuln, or an unsupported --strict option.

## 2. Pinned versions and provenance

| Component | Exact version / reference | Purpose |
|---|---|---|
| pip-audit | 2.10.1 in requirements-security.txt | Python package advisory audit |
| Bandit | 1.9.4 in requirements-security.txt | AST-based Python SAST |
| Gitleaks | 8.30.1 | Git-history secret scanning |
| Gitleaks Linux x64 SHA-256 | 551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb | Verifies the official versioned release archive before extraction |
| actions/checkout | 3d3c42e5aac5ba805825da76410c181273ba90b1 | Immutable full-SHA action reference |
| actions/setup-python | 6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 | Immutable full-SHA action reference |

The Gitleaks digest is taken from the official GitHub release asset metadata for the versioned gitleaks_8.30.1_linux_x64.tar.gz asset. The workflow downloads only that fixed version, verifies SHA-256, and fails before execution on any mismatch.

The Python scanner versions are exact top-level pins. Their transitive tool dependencies are not hash-locked in this milestone; a full hashed toolchain lock is a separate dependency-management task. The project's application requirements also remain range-based, so a new audit resolves the graph at run time.

Gitleaks upstream currently describes the project as feature-complete, with future releases focused on security fixes. Reassess its maintenance and supported release before each update and at least annually.

## 3. Workflow behavior

Workflow: .github/workflows/security.yml

Independent jobs run in parallel:

- secret-scan: full Git checkout, exact Gitleaks version and checksum validation, isolated detection/redaction/history/range fixtures, then event-specific production repository scan.
- dependency-audit: Python 3.12, exact pinned scanner installation, clean and vulnerable dependency fixtures, then complete requirements graph audit.
- bandit: Python 3.12, exact pinned scanner installation, synthetic unsafe/clean fixtures and Git ignore fixture, then application/migration SAST.

Triggers:
- Pull requests targeting main, chore/stage-0-governance-and-docs, or docs/security-ci-design.
- Pushes to main, chore/stage-0-governance-and-docs, docs/security-ci-design, feat/**, and fix/**.
- Manual workflow_dispatch.
- Weekly scheduled run at 03:17 UTC each Monday.

A weekly schedule runs only after the workflow is present on the repository default branch. Manual and scheduled runs perform a full-history Gitleaks scan; PRs scan the exact PR base-to-head range; pushes scan before-to-after. New-branch pushes with the all-zero before SHA use a full-history scan. Required commit objects are validated before a range scan; an unavailable PR base/head fails closed. If a push's old commit object is unavailable, the wrapper uses a full-history scan rather than silently scanning a partial range.

The workflow uses pull_request, never pull_request_target. All jobs have contents: read, use full-SHA pinned GitHub Actions, and receive no repository/application secrets. The secret-scanning job does not install project dependencies or execute application code. Raw Gitleaks reports are written only into an ephemeral temporary directory and are not uploaded as artifacts.

The existing .github/workflows/ci.yml is left unchanged. Its platform quality/PostgreSQL and Compose checks continue to execute independently according to their existing branch/event filters.

## 4. Failure-closed and output handling

A scanner cannot report PASS if its executable is absent, the version is wrong, history is incomplete, a report is absent or malformed, execution times out, or exit status contradicts the report. pip-audit resolver/advisory/network failures cannot be confused with an empty vulnerability result.

- Gitleaks runs with --redact. Its captured console output is never echoed raw. The wrapper prints only rule ID, path, line, commit, and a literal secret=[REDACTED]. Its JSON report remains temporary and is deleted after parsing.
- pip-audit JSON is parsed internally; the wrapper prints advisory ID, package, and resolved version, not raw process output or descriptions.
- Bandit JSON is parsed internally; the wrapper prints rule ID, severity, confidence, path, and line, never source snippets or raw scanner output.
- No raw scanner report is uploaded or attached to a PR.

Known unfixable vulnerabilities remain blocking. They are not silently ignored and no automatic remediation is attempted. A normal reviewed dependency update is required unless a specific, time-bounded Owner exception has been approved.

## 5. Exception and suppression policy

The initial .github/security-exceptions.json registry is empty. An exception must:
- Identify one scanner and an exact finding identity (Gitleaks fingerprint; pip advisory + package + version; or Bandit rule + path + line).
- Include a reason, approved_by: "its-reinold", a specific Project Owner-reviewed PR reference, timezone-aware approval and expiry timestamps.
- Expire no later than 30 days after approval. Expired, malformed, broad, duplicated, owner-mismatched, or unreferenced exceptions fail closed.
- Be reviewed again before renewal; no wildcard or permanent exception is supported.

Bandit # nosec comments are rejected unless they are rule-specific and match an exact active exception record. Inline Gitleaks allow-comments are prohibited; exceptions are filtered by exact fingerprint after the scanner has detected them, so the detection itself is never disabled.

.github/CODEOWNERS assigns the security workflow, scanner scripts, tool pins, Gitleaks configuration, exception registry, and CODEOWNERS file to @its-reinold. Repository rules must separately require Code Owner approval for changes to these paths; a CODEOWNERS file alone does not activate that repository setting.

## 6. Controlled validation fixtures

scripts/security/validate_fixtures.py provides isolated temporary fixtures. Each fixture creates disposable data in a system temporary directory and never commits the generated canary or vulnerable requirement.

| Fixture | Expected behavior |
|---|---|
| Clean Git repository | Gitleaks exits cleanly |
| Synthetic GitHub-token-shaped canary in PR commit range | Gitleaks detects it and blocks; console output does not contain the canary |
| Removed synthetic canary in old commit | Manual/full-history scan still detects the historical commit |
| Pull-request event with unavailable base commit object | Secret scanner fails closed |
| Exact finding exception vs adjacent fingerprint | Only the exact approved fingerprint matches; expired exception is rejected |
| Empty requirement graph | pip-audit completes with no known advisories |
| urllib3==1.26.4 disposable requirement | pip-audit detects a known advisory and exits non-zero |
| subprocess.Popen(..., shell=True) fixture | Bandit detects B602 at Medium/Medium or higher |
| Clean Python fixture | Bandit exits cleanly |
| .env, .env.local, .env.production | Normal Git staging ignores these files |
| .env.example | Remains trackable |

The workflow runs each fixture before scanning the repository. Fixture failure blocks the corresponding job.

## 7. Git ignore and repository protection

The root .gitignore ignores .env and .env.*, then explicitly re-includes !.env.example. The sample configuration is preserved. The Git ignore fixture verifies both git check-ignore and ordinary git add -A behavior in a temporary repository.

## 8. Findings and verification evidence

This section is updated with exact commit SHAs, workflow run URLs, job conclusions, actual scanner findings, and fixture outcomes after the new workflow runs. A tool is not marked PASS merely because its configuration exists.

## 9. Known limitations

- Exact top-level Python scanner pins are used, but scanner transitive dependencies are not yet hash-locked.
- The existing application dependency manifests remain version ranges; each pip-audit run audits the graph it resolves at that time.
- Gitleaks does not cover OS packages or container-image vulnerabilities. No image scanner is introduced here.
- Bandit is static analysis, not a dynamic exploitability assessment or penetration test.
- The GitHub native Secret Scanning, alert-routing, and push-protection settings were not changed or verified by this implementation.
- Weekly scheduling requires this workflow to be available on the repository default branch.
- Code Owner protection requires the corresponding repository ruleset/branch-protection setting to be enabled separately.
- No business feature, database schema, authentication, RBAC, or operational integration is introduced.
