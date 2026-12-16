# UG-SafeTrack Independent Security Test Report

**Assessment date:** 2026-12-16  
**Tested implementation baseline:** `feat/platform-readiness`  
**Baseline SHA:** `d9ffeba9b00c13f40445e3eb20efeea19afb14a5`  
**Assessment type:** Static repository review and executable Stage 0.1 verification design  
**Data boundary:** Synthetic demo only; no operational mine integration.

## 1. Executive result

The current platform exposes only process liveness and database readiness. It does not yet implement business APIs, user authentication, RBAC, personnel records, access processing, tracking, incidents, audit services, frontend screens, or simulator logic. Their security requirements are therefore future controls, not verified defects in this Stage 0.1 implementation.

The existing PR #2 CI evidence validates the readiness endpoint against a disposable PostgreSQL 17 service. It does not prove the entire container stack, business data integrity, authentication, authorization, or operational security.

## 2. Findings

| Finding | Severity | Component | Evidence / impact | Recommendation | Status |
|---|---|---|---|---|---|
| QA-SEC-001 | MEDIUM | `backend/Dockerfile` | No non-root `USER` is configured. The application therefore uses the base image's default root user. A compromised process could have more container privileges than required. | Create a dedicated unprivileged runtime user, own only required paths, then add a Docker build/runtime assertion. | OPEN — production config change belongs to implementation owner |
| QA-SEC-002 | MEDIUM | `docker-compose.yml` | Backend port mapping is `${APP_PORT:-8000}:8000` with no explicit loopback host IP. Docker publishes on all host interfaces by default. Current routes are low-risk probes, but future local development endpoints may be reachable from a LAN. | Bind to `127.0.0.1` by default; require explicit opt-in for LAN exposure. | OPEN — production Compose behavior change needs owner coordination |
| QA-SEC-003 | MEDIUM | `.github/workflows/ci.yml` | The implementation branch's previous workflow referenced third-party actions using mutable version tags rather than full commit SHAs. | QA branch pins checkout, setup-python, upload-artifact, and Gitleaks actions to full commit SHAs; policy script rejects future mutable references. | VERIFIED IN QA PR (#4) — 15 full-SHA action references passed the policy check on commit `aff2eebb0ba5869d94cde9b1f30016a7a79b593e` |
| QA-SEC-004 | MEDIUM | `.github/workflows/ci.yml`, dependency files | Baseline CI had no dependency vulnerability or secret scanning gate. Existing dependency declarations are bounded ranges, not a complete lockfile; resolved versions can vary over time. | Add pip-audit and Gitleaks in CI. Adopt a reviewed lock/constraints strategy before release; do not claim dependency reproducibility yet. | VERIFIED IN QA PR (#4): pip-audit reported no known vulnerabilities and Gitleaks reported no leaks; dependency lockfile remains OPEN |
| QA-SEC-005 | LOW | Test/CI framework | The earlier Stage 0 CI emitted a Starlette TestClient/httpx deprecation warning. PR #2 replaced TestClient with HTTPX ASGITransport; later readiness CI completed successfully. | Retain ASGITransport tests and monitor the resolved FastAPI/Starlette/HTTPX versions. Do not add httpx2 solely to silence the prior warning. | VERIFIED UPSTREAM — PR #2 CI evidence |
| QA-SEC-006 | INFORMATIONAL | `backend/app/main.py` | Readiness catches SQLAlchemyError, logs only the exception class, and returns a stable HTTP 503 envelope. The upstream tests assert the internal exception text is absent from the response. | Retain sanitized error contract; add auth and request-correlation coverage when those modules exist. | VERIFIED UPSTREAM — readiness tests |
| QA-SEC-007 | INFORMATIONAL | Repository / project boundary | No actual mine integration or real personnel data is required or permitted. | Keep fixtures, screenshots, IDs, zones, and events synthetic and label the UI/report as simulation. | PROJECT INVARIANT |

## 3. Active security checks in the QA branch

- Bandit scans `backend/app` for common Python security defects.
- pip-audit checks resolved dependencies for known advisories.
- Gitleaks scans repository content/history for accidentally committed secrets.
- A policy script requires every workflow action reference to use a complete 40-character commit SHA.
- The readiness API tests verify a database failure produces HTTP 503 without disclosing the synthetic exception detail.
- The Compose smoke test verifies liveness and database-backed readiness on a local disposable stack.

## 3. Verification evidence on the QA commit

**QA commit:** `aff2eebb0ba5869d94cde9b1f30016a7a79b593e`

- Push workflow: https://github.com/its-reinold/UG-SafeTrack/actions/runs/49708102348 — SUCCESS.
- Pull-request workflow: https://github.com/its-reinold/UG-SafeTrack/actions/runs/49708111939 — SUCCESS.
- G01/G02: 12 Python files already formatted; Ruff lint passed; mypy reported no issues in 6 source files; all 15 workflow action references passed the full-SHA policy.
- G03: 4 passed, 1 integration test deselected.
- G04: PostgreSQL 17 service became healthy; 1 integration test passed, 4 non-integration tests deselected.
- G06: Bandit passed; pip-audit reported no known vulnerabilities in the resolved dependency set; Gitleaks reported no leaks in both push and PR runs.
- G07: Compose config validation, build, startup, PostgreSQL-backed `/ready`, process `/health`, and teardown passed.

The Gitleaks checkout in the security job fetches full Git history so pull-request base/head ranges are available to the scanner. This prevents a missing shallow-history base revision from being confused with a successful secret scan.

Earlier failed QA runs are superseded by the two successful runs above. They were caused by QA workflow formatting and shallow-history configuration, not by a detected secret or application test failure.

These checks verify the current Stage 0.1 platform foundation only. They do not certify future business APIs, database migrations, authentication, RBAC, or browser workflows.

## 4. Threat model: STRIDE-oriented verification plan

| Threat | Attack surface | Impact / likelihood | Mitigation and verification | Residual risk |
|---|---|---|---|---|
| SQL injection | Future search/filter/event API inputs | High impact; likelihood depends on query construction | ORM/parameterized queries; payload tests against PostgreSQL; inspect raw SQL usage | Business query surface does not exist yet |
| Broken authentication | Future login/session endpoints | High impact; not currently applicable | Approved token/session lifecycle, secure password hashing, invalid/expired/disabled-user tests | Auth design and code absent |
| Broken function/object access | Future API object IDs and role routes | High impact; not currently applicable | Backend deny-by-default; full role matrix; IDOR/BOLA cross-object HTTP tests | RBAC matrix still requires owner approval |
| Credential exposure | Environment, logs, CI output, repository history | High impact; active scanning | .env ignore, no secrets in image context, Gitleaks, log/response assertions | Historical external copies cannot be recalled by scanner |
| Weak password storage | Future user persistence | High impact; not currently applicable | Argon2id or another approved modern password hash; test hash format and verification | User model/auth absent |
| Session/token leakage | Future browser and API authentication | High impact; not currently applicable | Secure token/cookie storage policy, expiry/revocation, no secrets in logs | Auth transport is not selected |
| Insecure configuration | Dockerfile, Compose, environment defaults | Medium/high; present hardening gaps | QA-SEC-001/002 remediation; Compose smoke and config checks | Host-specific deployment configuration remains unknown |
| Excessive error disclosure | API errors and application logs | Medium; readiness currently mitigated | Stable error envelope; assert secrets/driver text absent; log review | Business exception handlers absent |
| Mass assignment | Future Pydantic request schemas | High; not currently applicable | Separate create/update schemas; forbid sensitive fields; direct API tests | Schemas absent |
| Audit tampering | Future audit routes/database privileges | High; not currently applicable | No update/delete API; append-only service; independent DB tests; restrictive role | Audit model/service absent |
| Replay / duplicate events | Future simulator ingestion API | High; not currently applicable | Approved idempotency design (OD-08), unique persistence key, concurrent retry tests | OD-08 and ingestion API absent |
| Abuse / flooding | Future API endpoints | Medium/high; not currently applicable | Body-size/rate limits, pagination caps, abuse tests | Business API absent |
| Supply-chain compromise | Python dependencies and GitHub Actions | High impact; present workflow hardening gap | Full SHA action pins, pip-audit, dependency lock strategy, review updates | Python dependency ranges remain unlocked |
| Container escape / excess privilege | Backend container runtime | High impact; current least-privilege gap | Non-root user, minimal image, read-only FS/capabilities where supported, image scan | Runtime deployment profile not defined |

## 5. Out-of-scope tests

No external endpoint, production mine system, operational network, real RFID device, or real-personnel dataset was tested. No intrusive scanning or destructive action was performed. Security testing targets only repository code and disposable CI/local environments.

## 6. Release blockers

Before any business release:
- Close or explicitly accept QA-SEC-001 and QA-SEC-002.
- Approve the role/permission model and implement backend authorization.
- Implement auth/session, audit, idempotency, and event transaction controls.
- Test business migrations against disposable PostgreSQL 17.
- Add application-level rate and request-size limits.
- Complete threat tests and E2E tests after API/frontend exist.
- Keep all critical/high findings resolved or explicitly accepted by the Project Owner.
