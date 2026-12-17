# UG-SafeTrack Security CI — Implementation Report

**Task:** UGST-GPT01-SECURITY-CI-IMPLEMENTATION-010  
**Status:** Integrated in `integration/stage0-wave2`; verified through the exact-head GitHub Actions runs recorded in Section 8.  
**Scope:** Security automation, structured logging redaction, safe request correlation/error handling, regression tests, and a narrow extension of Platform CI Ruff coverage to `scripts/`; no business feature or schema was introduced.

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

The existing .github/workflows/ci.yml is updated narrowly: Ruff format and lint now cover `backend tests scripts`. The PostgreSQL test and Docker Compose smoke jobs retain their existing behavior and continue as separate Platform Foundation CI jobs.

The Security CI push trigger includes `integration/**`. For integration-branch push events, Gitleaks deliberately scans full Git history; the disposable integration-push fixture verifies that a removed synthetic canary is still detected without exposing its value.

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

### Integrated change set and source traceability

- Integration branch: `integration/stage0-wave2`.
- Canonical base: `chore/stage-0-governance-and-docs` — `06d5e8b6fe319e66ce57d22e5b67dc7c8a3f93bc`.
- Source PR #12: `f6d2143eb1f69355349c3752981cf3e00da836b8`; integration merge commit: `e8c333e26ace21136f0ddf004422a12393d612f3`.
- Source PR #7: `303dbc5c16b44f08f5be86eead9b5a4b4a56cab4`; integration merge commit: `26799ab2d4889e27c4ed57297d68f74364fa40bf`.
- Source PR #13: `caa91e9e7f933221b8f21a2450d539e93b55970f`; integration merge commit: `f94b69d380cf0f56c8c96a1577a65877f566e15f`.
- Integration security trigger/full-history scan correction: `8667d979c06f7c3a0cc4a6467b73d5df8e4f0206`.
- Final implementation/test SHA verified in this section: `bcf2d95d0a50ab57ad285d88dde3c6b2b408d2d4`.
- The three source commits are ancestors of the integration branch; each source-to-integration comparison had `behind_by=0`. The ordered merge commits retain each exact source SHA as a second parent. Integration-only security hardening and evidence commits are additional commits; source PR heads were not rewritten.

### Exact-head GitHub Actions evidence

The following runs both completed successfully on the same implementation/test SHA, `bcf2d95d0a50ab57ad285d88dde3c6b2b408d2d4`:

| Workflow | Run | Event | Job-level result |
|---|---|---|---|
| [Platform Foundation CI — run #49966786528](https://github.com/its-reinold/UG-SafeTrack/actions/runs/49966786528) | `49966786528` | `pull_request` | Backend quality and PostgreSQL tests — **SUCCESS**; Docker Compose clean startup and health checks — **SUCCESS** |
| [Security CI — run #49966778798](https://github.com/its-reinold/UG-SafeTrack/actions/runs/49966778798) | `49966778798` | `push` to integration branch | Gitleaks — **SUCCESS**; pip-audit — **SUCCESS**; Bandit — **SUCCESS** |

**Platform Foundation CI evidence from job logs**

- Ruff formatting: `24 files already formatted`.
- Ruff lint: `All checks passed!`.
- mypy: `Success: no issues found in 10 source files`.
- PostgreSQL-backed pytest: `34 passed in 0.81s`.
- Docker Compose configuration validation, image build, full stack startup, health checks, and teardown completed successfully.
- Liveness response: `{"status":"ok"}`.
- Database readiness response: `{"status":"ready","dependencies":{"database":"ok"}}`.

**Actual security scanner findings from job logs**

- **Gitleaks 8.30.1:** `PASS: Gitleaks 8.30.1; selected range scanned without findings.` The integration-branch push event selected a full-history scan. No unexcepted secret finding was reported in the repository history scanned by this run.
- **pip-audit 2.10.1:** `PASS: pip-audit 2.10.1; requirements-dev.txt graph has no known advisories.` No known advisory was reported in the resolved runtime + development dependency graph.
- **Bandit 1.9.4:** `PASS: Bandit 1.9.4; backend/app and backend/migrations passed Medium/Medium.` No blocking Medium/Medium-or-higher finding was reported in the scanned application and migration paths.

**Fixture and regression results**

- `python -m py_compile scripts/security/validate_fixtures.py`: **PASS** in each Security CI job.
- Gitleaks fixtures: **PASS** — clean scan, PR-range synthetic canary detection, redaction, removed-secret full-history detection, integration-push full-history detection, incomplete required PR range rejection, exact exception identity, and expiry policy.
- pip-audit fixtures: **PASS** — empty dependency graph accepted; disposable vulnerable `urllib3==1.26.4` fixture generated a blocking advisory as expected.
- Bandit fixtures: **PASS** — synthetic B602 finding detected; clean Python fixture accepted.
- Git ignore fixture: **PASS** — `.env` and `.env.*` ignored during ordinary staging while `.env.example` remained trackable.
- Added logging regression tests cover Basic Authorization, quoted secrets containing whitespace, free-text DSN/connection strings, non-PostgreSQL database URLs, bytes, custom objects, and preservation of safe values.
- Added request-correlation regressions cover malformed non-ASCII request IDs, raw path-token non-disclosure, and mapped HTTP error message non-disclosure while preserving the established safe `DATABASE_UNAVAILABLE` response.
- Existing and added test suite: **34 passed** on implementation/test SHA `bcf2d95...`.

### Final documentation snapshot and remaining boundaries

This Section 8 records the exact implementation/test SHA and the matching completed workflow evidence above. The documentation-only reconciliation that embeds this evidence changes the branch head; the final branch snapshot is then rechecked by Platform and Security CI. The exact final branch-head SHA and its latest matching workflow run IDs are recorded in Draft PR #19 and its Checks tab.

Local workstation execution is **NOT_RUN** by this agent. The results above are from GitHub-hosted runners only. Independent GPT-02 QA, Project Owner workstation Docker execution, and Project Owner acceptance remain separate gates.

## 9. Known limitations

- Exact top-level Python scanner pins are used, but scanner transitive dependencies are not yet hash-locked.
- The existing application dependency manifests remain version ranges; each pip-audit run audits the graph it resolves at that time.
- Gitleaks does not cover OS packages or container-image vulnerabilities. No image scanner is introduced here.
- Bandit is static analysis, not a dynamic exploitability assessment or penetration test.
- The GitHub native Secret Scanning, alert-routing, and push-protection settings were not changed or verified by this implementation.
- Weekly scheduling requires this workflow to be available on the repository default branch.
- Code Owner protection requires the corresponding repository ruleset/branch-protection setting to be enabled separately.
- No business feature, database schema, authentication, RBAC, or operational integration is introduced.
