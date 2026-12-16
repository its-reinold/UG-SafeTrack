# UG-SafeTrack Requirement-to-Test Matrix

**Baseline:** Stage 0.1 platform readiness  
**Status vocabulary:** PASS, FAIL, NOT RUN, BLOCKED  
**Important:** A future test is not a current defect merely because its feature is intentionally unimplemented.

## 1. Current executable tests

| Test ID | Scenario | Preconditions | Assertion / expected result | Test location | Status on this branch before CI |
|---|---|---|---|---|---|
| PLAT-001 | Process liveness response | API process is running | `GET /health` returns HTTP 200 and `{"status":"ok"}` | `tests/test_health.py` | PASS — GitHub Actions run #12 |
| PLAT-002 | Liveness independence | Database probe is patched to fail | `GET /health` still returns HTTP 200; readiness dependency is not called | `tests/test_health.py` | PASS — GitHub Actions run #12 |
| PLAT-003 | PostgreSQL readiness | Disposable PostgreSQL 17 is healthy | `GET /ready` returns HTTP 200 and database status `ok` after the real query | `tests/test_readiness.py` | PASS — GitHub Actions run #12 |
| PLAT-004 | Sanitized DB failure | Database probe raises SQLAlchemyError containing a synthetic private detail | `GET /ready` returns HTTP 503 with stable `DATABASE_UNAVAILABLE`; private detail is absent from response and captured log | `tests/test_readiness.py` | PASS — GitHub Actions run #12 |
| PLAT-005 | Readiness query contract | Probe connection is controlled by a unit fake | Probe executes exactly `SELECT 1`; no business write is issued | `tests/test_readiness.py` | PASS — GitHub Actions run #12 |
| PLAT-006 | Compose runtime smoke | Docker Compose and Docker daemon available | Compose config/build/start succeeds; `/ready` and `/health` return expected payloads | `scripts/qa/compose_smoke.py` + CI | PASS — GitHub Actions run #12; WORKSTATION NOT RUN |

## 2. Access Management — A01-A07

| Test ID | Required scenario | Expected invariant | Status |
|---|---|---|---|
| ACC-A01 | Unknown tag, unassigned tag, inactive personnel, mismatched tag/personnel association | Invalid scan rejected; access state unchanged; rejection retained with raw submitted identifier when unresolved | BLOCKED — access API/service absent |
| ACC-A02 | Valid ENTRY from OUTSIDE | Exactly one accepted ENTRY; derived state becomes INSIDE | BLOCKED |
| ACC-A03 | Valid EXIT from INSIDE | Exactly one accepted EXIT; derived state becomes OUTSIDE | BLOCKED |
| ACC-A04 | EXIT from OUTSIDE | Rejected; no state transition | BLOCKED |
| ACC-A05 | Duplicate ENTRY while INSIDE | Rejected; accepted history/state unchanged | BLOCKED |
| ACC-A06 | Rejected attempt persistence | Rejection is committed and visible through a separate DB connection after HTTP response | BLOCKED |
| ACC-A07 | Concurrent ENTRY/EXIT attempts | Independent PostgreSQL connections serialize per-person transitions; no contradictory state | BLOCKED |

## 3. Tracking Management — T01-T06

| Test ID | Required scenario | Expected invariant | Status |
|---|---|---|---|
| TRK-T01 | Unknown tag/checkpoint and mismatched association | Invalid detection rejected; valid association is consistent | BLOCKED — tracking API/service absent |
| TRK-T02 | Multiple valid detections | Every accepted detection appends a new immutable row | BLOCKED |
| TRK-T03 | Newest, equal timestamp, and delayed arrival | Latest detection follows approved ordering; unresolved equal-time candidates return AMBIGUOUS | BLOCKED — OD-02 pending |
| TRK-T04 | Detection metadata and freshness output | Timestamp, age, and freshness are exposed consistently | BLOCKED |
| TRK-T05 | Tracking/access separation | Tracking write does not create or modify access events or access state | BLOCKED |
| TRK-T06 | No event and age boundaries | UNKNOWN without an event; FRESH/STALE follow approved threshold and boundary | BLOCKED — OD-03 pending |

## 4. Emergency Management — E01-E05

| Test ID | Required scenario | Expected invariant | Status |
|---|---|---|---|
| INC-E01 | Authorized incident creation | Incident stores creator, type, illustrative zone, timestamp, and initial lifecycle state | BLOCKED — incident API/service absent |
| INC-E02 | Personnel snapshot at creation point | Snapshot is consistent with one approved PostgreSQL snapshot point; failed snapshot rolls back incident | BLOCKED — OD-09 pending |
| INC-E03 | Per-person initial status | Each membership starts with one permitted status; unique incident/personnel membership | BLOCKED |
| INC-E04 | Status transition and audit atomicity | Invalid transitions rejected; a status update and its audit record commit/rollback together | BLOCKED — OD-04/OD-07 pending |
| INC-E05 | Safety wording | UI/report states administrative information only; no physical-safety confirmation claim | BLOCKED — frontend absent |

## 5. Authentication and RBAC — RBAC-01-RBAC-15

Each case must send HTTP requests directly to the backend. Frontend visibility is never the authorization assertion.

| Test ID | Required scenario | Expected result | Status |
|---|---|---|---|
| RBAC-01 | Missing token/session | 401 for protected endpoint | BLOCKED — auth absent |
| RBAC-02 | Invalid token/session | 401; no protected data | BLOCKED |
| RBAC-03 | Expired token/session | 401; refresh/re-auth policy follows approved contract | BLOCKED |
| RBAC-04 | Disabled user | 401/403 according to approved auth contract | BLOCKED |
| RBAC-05 | Wrong role for function | 403; no side effect | BLOCKED |
| RBAC-06 | Direct API access bypassing UI | Backend denies unauthorized request | BLOCKED |
| RBAC-07 | IDOR/BOLA across personnel/incident IDs | 403 or 404 without object disclosure | BLOCKED |
| RBAC-08 | Mass assignment of role/status/owner fields | Server ignores or rejects unauthorized fields | BLOCKED |
| RBAC-09 | Privilege escalation | User cannot elevate own role or permissions | BLOCKED |
| RBAC-10 | Viewer mutation attempt | Read-only role receives 403 | BLOCKED |
| RBAC-11 | Role revocation with active session | Next protected request reflects revoked permission | BLOCKED |
| RBAC-12 | Logout replay | Logged-out/revoked credential is rejected under approved session model | BLOCKED |
| RBAC-13 | Unknown role value | Deny by default; no fallback privilege | BLOCKED |
| RBAC-14 | Cross-object data access | Tenant/object/owner boundary is enforced where defined | BLOCKED |
| RBAC-15 | Full role/permission matrix | Every protected endpoint matches explicitly approved matrix | BLOCKED — owner approval pending |

## 6. Database and migration — DB-01 onward

| Test ID | Required scenario | Expected invariant | Status |
|---|---|---|---|
| DB-01 | Primary keys | Duplicate PK rejected | BLOCKED — business schema absent |
| DB-02 | Foreign keys | Orphan references rejected | BLOCKED |
| DB-03 | Unique and composite unique | Duplicate usernames/tag UIDs/zone and checkpoint codes rejected according to approved schema | BLOCKED |
| DB-04 | Check constraints | Invalid status/event vocabulary rejected | BLOCKED |
| DB-05 | Nullability | Accepted/rejected event nullability rules enforced | BLOCKED |
| DB-06 | Referential deletion policy | Historical relationships preserved; delete/deactivate behavior follows approved policy | BLOCKED |
| DB-07 | Transaction rollback | Failed multi-write business transaction leaves no partial rows | BLOCKED |
| DB-08 | Independent connection visibility | Committed rejection/event/audit visible from separate PostgreSQL connection | BLOCKED |
| DB-09 | Row locking/concurrent writes | No conflicting access state under concurrent requests | BLOCKED |
| DB-10 | Alembic revision graph | Exactly one supported head unless an explicitly reviewed merge revision exists | BLOCKED — no business revisions |
| DB-11 | Empty database upgrade | Empty PostgreSQL 17 upgrades to head and expected schema exists | BLOCKED |
| DB-12 | Previous supported upgrade | Previous release schema upgrades without data loss | BLOCKED |
| DB-13 | Disposable downgrade/recovery | Downgrade/recovery behavior matches reviewed migration policy | BLOCKED |
| DB-14 | Model/schema drift | Alembic autogenerate comparison has no unexplained drift | BLOCKED |
| DB-15 | Append-only event/audit history | Application cannot silently update/delete protected history | BLOCKED |

## 7. Security — SEC-01 onward

| Test ID | Required scenario | Expected invariant | Status |
|---|---|---|---|
| SEC-01 | SQL injection payloads | Parameterized/ORM queries do not execute injected SQL | BLOCKED — business input endpoints absent |
| SEC-02 | XSS through untrusted values | Frontend renders untrusted data as text, not executable markup | BLOCKED — frontend absent |
| SEC-03 | CSRF | Cookie-authenticated state changes require approved CSRF protection | BLOCKED — auth model absent |
| SEC-04 | Replay/idempotency | Duplicate key/payload follows approved ADR result; conflict reuse returns approved error | BLOCKED — OD-08 pending |
| SEC-05 | Request flooding | Rate/abuse controls enforce configured limits | BLOCKED |
| SEC-06 | Oversized body | Request size is bounded and rejection is safe | BLOCKED |
| SEC-07 | Excessive pagination | Page size and cursor inputs are bounded | BLOCKED |
| SEC-08 | Timestamp manipulation | UTC, future skew and ordering follow approved policy | BLOCKED — OD-06 pending |
| SEC-09 | Information disclosure | Errors/logs do not expose credentials, SQL, stack traces, or internal host details | PASS for readiness API response/log behavior; business error paths BLOCKED |
| SEC-10 | Secret leakage | Gitleaks scans repository content/history in CI | PASS — GitHub Actions run #12 |
| SEC-11 | Dependency vulnerabilities | pip-audit scans resolved project dependencies | PASS — GitHub Actions run #12 |
| SEC-12 | Static Python security | Bandit scans backend application code | PASS — GitHub Actions run #12 |
| SEC-13 | Audit modification/deletion | Application routes cannot mutate/delete audit history | BLOCKED — audit service absent |
| SEC-14 | Unsafe container privileges | Container runs as non-root with least privilege | OPEN FINDING — current Dockerfile uses default root |
| SEC-15 | Host interface exposure | Local Compose endpoints bind only to loopback unless LAN exposure is approved | OPEN FINDING — current backend port mapping has no explicit loopback IP |

## 8. Frontend E2E — E2E-01 onward

| Test ID | Required scenario | Status |
|---|---|---|
| E2E-01 | Load app and login | BLOCKED — frontend/auth absent |
| E2E-02 | Role-specific navigation | BLOCKED |
| E2E-03 | Create synthetic personnel and assign tag | BLOCKED |
| E2E-04 | Create site/zone/checkpoint | BLOCKED |
| E2E-05 | Valid ENTRY and duplicate ENTRY rejection history | BLOCKED |
| E2E-06 | Tracking event and unchanged access state | BLOCKED |
| E2E-07 | FRESH/STALE/UNKNOWN/AMBIGUOUS rendering | BLOCKED |
| E2E-08 | Incident creation and consistent snapshot | BLOCKED |
| E2E-09 | Status update and audit history | BLOCKED |
| E2E-10 | Reports/export and permission checks | BLOCKED |
| E2E-11 | Logout and protected-page denial | BLOCKED |
| E2E-12 | Unauthorized/malformed/API failure/loading/empty states | BLOCKED |

## 9. Acceptance note

PLAT-001 through PLAT-006 have executable PASS evidence on QA commit `aff2eebb0ba5869d94cde9b1f30016a7a79b593e`. ACC/TRK/INC/RBAC/DB/business SEC/E2E entries remain blocked or open as stated. They must become executable tests after the relevant feature, API contract, data model, and required ADR approvals are delivered.
