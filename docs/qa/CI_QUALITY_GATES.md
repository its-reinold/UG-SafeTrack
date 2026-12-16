# UG-SafeTrack CI Quality Gates

**Workflow:** `.github/workflows/ci.yml`  
**Applies to:** pull requests to `main`, plus pushes to `main`, `feat/**`, `test/**`, `docs/**`, and `chore/**`.

## 1. Active gates

| Gate | Tool / command | Current subject | Status |
|---|---|---|---|
| G01 | `ruff check`, `ruff format --check` | Backend app, tests, QA scripts | ACTIVE |
| G02 | `mypy backend/app` | Implemented backend application package | ACTIVE |
| G03 | `pytest -m "not integration"` | Unit/API contract tests | ACTIVE |
| G04 | PostgreSQL 17 service + `pytest -m integration` | Real PostgreSQL readiness request | ACTIVE |
| G05 | Alembic revision graph, empty upgrade, drift and rollback | Business schema/migrations | BLOCKED — no business migration exists |
| G06 | Bandit, pip-audit, Gitleaks | Python code, resolved dependencies, repository secrets | ACTIVE |
| G07 | Docker Compose config/build/start and HTTP smoke | Current backend + PostgreSQL containers | ACTIVE |
| G08 | Browser/API E2E | Full application workflows | BLOCKED — frontend and business APIs do not exist |

## 2. Latest Stage 0.1 QA evidence

**Verified commit:** `aff2eebb0ba5869d94cde9b1f30016a7a79b593e`

- Push run: https://github.com/its-reinold/UG-SafeTrack/actions/runs/49708102348 — SUCCESS.
- Pull Request run: https://github.com/its-reinold/UG-SafeTrack/actions/runs/49708111939 — SUCCESS.
- G01/G02: Ruff format, Ruff lint, mypy, and 15-action full-SHA policy all passed.
- G03: 4 passed, 1 integration deselected.
- G04: 1 PostgreSQL 17 integration test passed, 4 non-integration deselected.
- G06: Bandit passed; pip-audit found no known vulnerabilities; Gitleaks found no leaks.
- G07: Compose config/build/start, `/ready`, `/health`, teardown passed.

G05 remains BLOCKED because no business migration exists. G08 remains BLOCKED because the frontend/business workflows do not exist.

## 3. Workflow safety

- Workflow permissions are `contents: read`.
- No repository secret is used in pull-request jobs.
- Jobs have explicit timeouts.
- Third-party actions are pinned to full 40-character commit SHAs.
- Test reports and dependency scan output are uploaded as short-retention, non-hidden artifacts.
- Gitleaks comments and SARIF artifact upload are disabled; the workflow does not require write permissions.
- Integration tests use a disposable PostgreSQL 17 service and a CI-only synthetic credential.
- A skipped PostgreSQL test is reported as skipped/NOT RUN; it is never considered proof of PostgreSQL integration.
- The CI workflow does not run Alembic business migrations or browser tests before those components exist.

## 4. Action pin inventory

| Action | Version | Immutable commit SHA |
|---|---|---|
| actions/checkout | v7.0.1 | `3d3c42e5aac5ba805825da76410c181273ba90b1` |
| actions/setup-python | v7.1.0 | `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0` |
| actions/upload-artifact | v7.0.2 | `cf430e030ddbb5b0abf93d22962f4752f3646cd9` |
| gitleaks/gitleaks-action | v3.0.0 | `e0c47f4f8be36e29cdc102c57e68cb5cbf0e8d1e` |

Action releases were checked against their upstream GitHub release/tag records on 2026-12-16. The action-pin script prevents regressions to mutable tags.

## 5. Future gate activation criteria

- Activate G05 only after the first approved business migration is created.
- Extend G04 with FK, unique/check constraint, commit visibility, row-lock, concurrent access, incident snapshot, and migration tests once the corresponding schema/services exist.
- Add RBAC security tests only after authentication and the permission matrix are approved and implemented.
- Add Playwright or another browser E2E tool only after a real frontend workflow exists.
- Do not make future-stage checks green through skips or placeholder tests. Mark them BLOCKED until executable subject matter is available.

## 6. Branch protection recommendation

Configure repository rules outside the workflow:
- Require pull requests for `main`.
- Require the applicable CI checks before merge.
- Require conversation resolution and at least one independent review for business-code PRs where practical.
- Disallow force pushes and deletion of `main`.
- Do not allow routine development commits directly to `main`.

Branch protection is an owner-controlled repository setting; the QA workflow does not claim it is enabled.
