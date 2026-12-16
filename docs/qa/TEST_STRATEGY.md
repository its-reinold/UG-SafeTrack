# UG-SafeTrack QA Test Strategy

**Owner:** GPT 02 — Independent QA, Security & DevSecOps  
**Baseline under review:** `feat/platform-readiness`  
**Base commit:** `d9ffeba9b00c13f40445e3eb20efeea19afb14a5`  
**QA scope:** Stage 0.1 platform hardening; future business tests are planned but blocked until their implementation and ADR approvals exist.

## 1. Test layers

| Layer | Tool | Purpose | Current status |
|---|---|---|---|
| Unit/API contract | pytest + HTTPX ASGITransport | Liveness/readiness response, sanitized failure, probe contract | ACTIVE |
| PostgreSQL integration | pytest + PostgreSQL 17 | Verify the actual readiness query against PostgreSQL | ACTIVE |
| Migration validation | Alembic + disposable PostgreSQL | Revision graph, upgrade, drift, recovery | BLOCKED — no business migration exists |
| Business regression | pytest + PostgreSQL | A01-A07, T01-T06, E01-E05 | BLOCKED — business services do not exist |
| Authentication/RBAC | pytest HTTP requests | Every protected endpoint against all four roles | BLOCKED — authentication/RBAC not implemented |
| Security tests | Bandit, pip-audit, Gitleaks | Static security, known dependency vulnerabilities, secret detection | ACTIVE |
| Container runtime | Docker Compose + smoke script | Config validation, image build, database-backed readiness and liveness | ACTIVE in CI; workstation result must be reported separately |
| Browser E2E | Playwright or approved browser automation | Integrated user workflows | BLOCKED — frontend is a placeholder |

## 2. Test execution principles

- Use only synthetic personnel, tag identifiers, zones, checkpoints, accounts, incidents, and event data.
- Do not use SQLite as a substitute for PostgreSQL integration, migration, transaction, locking, or concurrency tests.
- Keep unit/API contract tests independent of database availability by mocking only the database boundary where the test explicitly targets failure behavior.
- Tests marked `integration` must run against the PostgreSQL 17 service configured in CI.
- A skipped test is NOT RUN, not PASS. The PostgreSQL integration job must not silently fall back to SQLite.
- Keep test functions independent. Avoid mutable global data and order-dependent execution.
- Use fixed timezone-aware UTC timestamps and an injected clock for all future time-dependent business tests.
- Use deterministic seeded data. Never depend on wall-clock sleeps to order concurrent transactions.
- For concurrency tests, use independent PostgreSQL connections/sessions and synchronization barriers/events. Capture and assert the committed state from a separate connection.
- For non-concurrent DB tests, use transaction rollback or a test-isolated schema. For tests that must prove commit visibility or independent concurrent writes, use a disposable schema/database per test or test class and clean it explicitly.
- Run the simulator only through its HTTP API boundary. It must never insert directly into application tables.
- Keep browser/API workflows local and synthetic; do not send intrusive traffic to external systems.

## 3. Current Stage 0.1 fixture design

No business fixture factory is created yet because there are no business models or tables. The active API tests use:
- A process-local HTTPX ASGI transport for HTTP request/response assertions.
- A disposable PostgreSQL 17 service for the readiness integration test.
- A controlled SQLAlchemy error for readiness-failure tests.
- A fake connection only for the isolated assertion that the health probe executes exactly `SELECT 1`.

The fake connection does not replace PostgreSQL transaction or migration tests.

## 4. Future synthetic fixture catalogue

Create reusable factory fixtures when the corresponding application models exist:

- Four roles: Administrator, Safety Officer, Supervisor, Viewer.
- One synthetic account per role; no default or published passwords.
- Active and inactive synthetic personnel.
- Assigned, unassigned, inactive, and historically reassigned synthetic tags.
- Multiple synthetic sites, zones, and checkpoints with stable codes.
- Accepted and rejected access events.
- Tracking events with fixed UTC `detected_at` and server `received_at` values, including equal timestamps and delayed arrivals.
- Incidents with permitted and terminal statuses.
- Incident-personnel snapshot entries and audit records.

Fixtures must never use actual employee details, mine identifiers, RFID UIDs, credentials, or operational layouts.

## 5. Isolation and cleanup

- Use function-scoped fixtures by default.
- Use explicit transaction rollback for tests whose behavior is fully transactional and does not require observing a commit from another connection.
- Use disposable PostgreSQL schemas or databases for migration, append-only, commit-visibility, and concurrency cases.
- Ensure one test's committed fixture rows cannot affect another test. Use unique test identifiers plus scoped cleanup.
- Never run destructive downgrade or cleanup against a shared or developer production-like database.
- Confirm schema cleanup is executed in a `finally` block so a failed test does not leak fixtures into subsequent runs.

## 6. Required evidence

Every QA run must report:
- Exact tested branch and commit SHA.
- Exact command and exit status.
- Number of passed, failed, skipped, and deselected tests.
- PostgreSQL version for integration tests.
- Migration revision/graph evidence when migrations exist.
- CI workflow run URL.
- Any NOT RUN/BLOCKED tests and the reason.
- Defect references with severity and reproducible test/log evidence.

Coverage percentage is a diagnostic indicator only. Acceptance is based on explicit assertions for business invariants, transaction boundaries, authorization, and externally visible contracts.
