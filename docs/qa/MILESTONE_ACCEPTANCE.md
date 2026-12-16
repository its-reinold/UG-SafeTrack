# UG-SafeTrack QA Milestone Acceptance

## 1. Stage 0.1 — Platform QA automation foundation

**Scope:** Current liveness/readiness platform only; no business schema, authentication, RBAC, access, tracking, incidents, frontend, or simulator implementation.

| Acceptance item | Evidence required | Status before QA branch CI |
|---|---|---|
| Branch starts from exact implementation baseline | Branch `test/independent-qa-devsecops` based on `d9ffeba9b00c13f40445e3eb20efeea19afb14a5` | PASS — branch creation verified |
| Test IDs and pytest markers are consistent | pytest.ini, PLAT-001..PLAT-006 matrix | IMPLEMENTED — CI PENDING |
| Liveness independent of DB | HTTP test with failing probe stub | IMPLEMENTED — CI PENDING |
| Readiness against PostgreSQL 17 | Integration test in real PostgreSQL service job | IMPLEMENTED — CI PENDING |
| Sanitized database failure | HTTP 503 and no exception detail in response/log | IMPLEMENTED — CI PENDING |
| Probe is read-only | Unit assertion for exact `SELECT 1` | IMPLEMENTED — CI PENDING |
| Ruff formatting/lint and mypy | Dedicated quality job | IMPLEMENTED — CI PENDING |
| Bandit, pip-audit, Gitleaks | Security job | IMPLEMENTED — CI PENDING |
| GitHub Actions pinned to full SHAs | Automated policy script | IMPLEMENTED — CI PENDING |
| Compose config/build/runtime smoke | Disposable Compose job | IMPLEMENTED — CI PENDING |
| Docker workstation smoke test | Owner/developer workstation with Docker Engine/Desktop | NOT RUN — local daemon unavailable to this reviewer |
| Dockerfile non-root runtime | Production config update and runtime test | OPEN FINDING |
| Backend host port loopback default | Compose production config review/update | OPEN FINDING |
| Business database migration tests | Approved business schema + migration | BLOCKED — no migration exists |
| Authentication/RBAC test matrix | Implemented authentication and approved permission matrix | BLOCKED |
| ACC/TRK/INC business regression | Implemented corresponding APIs/services | BLOCKED |
| Simulator/API integration | Implemented simulator and ingestion endpoint | BLOCKED |
| Browser E2E | Implemented frontend | BLOCKED |

## 2. Acceptance verdict

The QA automation branch is not accepted as PASS until its own required GitHub Actions checks complete successfully. The implementation branch's earlier PR #2 PostgreSQL CI success is upstream evidence and must not be substituted for a run of this QA branch.

Expected completion evidence:
- Exact QA branch commit SHA.
- CI workflow URL and job conclusions.
- Test counts, including skipped tests.
- Bandit and pip-audit outcome.
- Gitleaks result.
- Docker Compose smoke outcome.
- Explicit NOT RUN/BLOCKED work.

## 3. Business milestone acceptance remains separate

- A01-A07, T01-T06, E01-E05, RBAC-01..15, DB-01 onward, SEC business tests, and E2E-01 onward remain BLOCKED as shown in TEST_MATRIX.md.
- No business migration may be tested or approved until OD-01 through OD-09 and the permission/API contracts receive explicit Project Owner approval.
- A green Stage 0.1 pipeline does not establish application completeness or operational safety.
