# UG-SafeTrack Implementation Roadmap

**Status:** Planned milestone sequence  
**Current code baseline:** Stage 0 foundation  
**Rule:** A milestone is not complete until its exit criteria are supported by test or review evidence.

## 1. Roadmap principles

- Implement in dependency order; do not build UI against unstable API contracts.
- Resolve and record all relevant Open Decisions before creating the physical business schema.
- Keep the v1.0 system as a modular monolith unless an approved ADR establishes a justified change.
- Use synthetic data only.
- Keep access state separate from checkpoint tracking data.
- Treat incident/personnel status as administrative information, not proof of physical safety.
- Do not claim integration with actual mine infrastructure.

## 2. Milestone overview

| Milestone | Scope | Depends on | Exit gate |
|---|---|---|---|
| 00 | Existing repository foundation | — | Existing scaffold and baseline evidence inventoried |
| 00.1 | Governance and documentation | 00 | README, workflow, roadmap, validation report, PR template reviewed |
| 00.2 | Platform runtime readiness | 00 | Independent liveness/readiness probes, PostgreSQL-backed CI, and local Compose smoke test evidenced |
| 01 | Architecture and ADR finalization | 00.1, 00.2 | OD-01..OD-09 and permission/API design decisions explicitly approved |
| 02 | Backend core and database | 01 | Models, initial migration, seed strategy, PostgreSQL integration tests pass |
| 03 | Authentication, RBAC, and audit foundation | 02 | Auth flows, deny-by-default permissions, audit tests pass |
| 04 | Master data | 02, 03 | Personnel, tags, sites, zones, checkpoints CRUD and constraints tested |
| 05 | Access engine | 04 | A01-A07 pass, including PostgreSQL concurrency validation |
| 06 | Tracking engine and simulator | 04, 05 | T01-T06 pass; simulator uses API only; tracking never changes access state |
| 07 | Emergency management | 03, 05 | E01-E05 pass; incident snapshot consistency and audit verified |
| 08 | Dashboard and reporting | 03-07 | Database-derived metrics, filters, export, role permissions tested |
| 09 | Frontend integration | 03-08 | Required pages work with API; safe rendering and required disclaimers verified |
| 10 | DevOps and end-to-end hardening | 02-09 | Reproducible Compose, quality/security gates, E2E and recovery checks pass |
| 11 | Release candidate and portfolio release | 10 | Acceptance matrix complete, documentation/demo reviewed, release artifacts verified |

Milestones may be split into smaller pull requests where that makes review and rollback safer. Dependencies must remain respected even when work is split.

## 3. Current milestone status

### Stage 00 — Foundation

**Observed baseline:** FastAPI liveness endpoint, PostgreSQL Compose service, SQLAlchemy/Alembic scaffolding, logical specifications, one pytest health test, and a GitHub Actions workflow are present.

**Not implemented at this stage:** business ORM models, physical business tables, migrations, authentication, RBAC, access/tracking/incident business logic, frontend UI, and simulator behavior.

**Main-branch baseline:** the observed `main` commit contains the liveness-only `GET /health` endpoint and one health test. A separate Draft PR #2 adds `GET /ready` and PostgreSQL-backed CI; its CI run #4 passed 3 tests against PostgreSQL 17.12. The branch is not merged into `main`.

**Outstanding validation:** Docker Compose full-stack startup on a developer workstation remains NOT RUN. Business models, migrations, authentication, RBAC, domain services, frontend, and simulator remain NOT IMPLEMENTED.

### Stage 00.1 — Governance and documentation

Deliverables:

- Root README with accurate Stage 0 status and reproducible local instructions.
- Development workflow.
- Implementation roadmap.
- ADR process and template.
- Pull request template.
- Updated Stage 0 validation report with evidence and limitations.

Exit gate: documentation is internally consistent, current test status is evidenced, and no unfinished feature is described as implemented.

### Stage 00.2 — Platform runtime readiness

**Status: IN PROGRESS / CONDITIONAL PASS.** The separate branch `feat/platform-readiness` (Draft PR #2) adds a database-backed `GET /ready`, preserves dependency-independent `GET /health`, makes the Compose backend health check use readiness, loopback-binds the local PostgreSQL port, and runs three tests against a PostgreSQL 17.12 CI service.

**Evidence:** GitHub Actions run #4 completed successfully; its test step reported `3 passed in 0.50s`. The test-typing and evidence-documentation follow-up commits were locally re-tested (3 passed). The workstation Docker Compose smoke test is NOT RUN because the current execution environment has no Docker daemon. Do not mark this milestone fully PASS until that local runtime check is recorded.

### Stage 01 — Architecture and decision finalization

The following decisions are open in the current specification and must not be silently assumed:

| ID | Decision | Required outcome before schema implementation |
|---|---|---|
| OD-01 | Tag assignment cardinality and reassignment history | Define active assignment uniqueness and historical reassignment representation |
| OD-02 | Tracking-event tie-break for equal detection timestamps | Define deterministic ordering and ambiguity behavior |
| OD-03 | Tracking freshness threshold and possible per-zone differences | Define configurable freshness behavior |
| OD-04 | Incident lifecycle and allowed transitions | Define valid incident states and transitions |
| OD-05 | Incident location granularity | Confirm the location reference/model |
| OD-06 | Timestamp ingestion, timezone, and normalization | Define accepted timestamp format, UTC storage, and ordering |
| OD-07 | Audit retention and system actor policy | Define actor representation and retention policy |
| OD-08 | Idempotency, replay protection, and canonical event ordering | Define retry/replay handling and stable event-ingestion ordering |
| OD-09 | Incident snapshot point and isolation semantics | Define the snapshot's logical time boundary and transaction/isolation strategy |

The project owner must explicitly approve each of OD-01 through OD-09. Record each approved decision in a numbered ADR; link the ADR from SPEC and ERD where applicable. A recommendation or implementation agent's proposal is not approval. If a decision is not approved, leave it open and block only the dependent implementation.

Also finalize the canonical backend package structure, API error format, pagination and versioning conventions, role/permission matrix, transaction strategy for A07 and E02, and synthetic seed-data scope.

Exit gate: every blocking design decision has explicit owner approval and an ADR; API/data contracts are mutually consistent.

### Stage 02 — Backend core and database

Scope:

- Centralized typed environment configuration with fail-fast validation.
- Database engine/session lifecycle and request-scoped session dependency.
- Twelve logical entities from the approved ERD, adjusted only through approved ADRs.
- PostgreSQL keys, foreign keys, unique/check constraints, indexes, and documented deletion policies.
- Alembic initial migration and model metadata registration.
- Synthetic, idempotent seed data.
- Separate liveness and database readiness semantics.
- PostgreSQL integration fixtures and migration tests.

Exit gate: empty PostgreSQL database upgrades to head; expected tables and constraints exist; Alembic reports no model/migration drift; migration rollback/recovery behavior is tested; integration tests pass using PostgreSQL; no production credentials or real operational data are introduced.

### Stage 03 — Authentication, RBAC, and audit foundation

Scope:

- Password hashing and verification.
- Token/session lifecycle according to an approved ADR.
- Login, logout, and current-user API.
- Four project roles: Administrator, Safety Officer, Supervisor, Viewer.
- Backend permission matrix and deny-by-default enforcement.
- Audit service and protected audit query endpoint.
- Generic authentication failure responses and login abuse controls.

Exit gate: authentication tests, token validation tests, full route permission matrix, and audit secrecy tests pass.

### Stage 04 — Master data

Scope:

- Personnel create/read/update/deactivate.
- Tag registration, assignment, revocation, and reassignment according to OD-01.
- Mine site, zone, and checkpoint management.
- Search, filtering, pagination, stable validation, and conflict responses.
- Audit records for sensitive master-data changes.

Exit gate: database and API constraints prevent invalid relationships and duplicate active assignments; role tests pass.

### Stage 05 — Access engine

Scope:

- ENTRY/EXIT scan processing.
- A01-A07 business rules, including the owner-approved OD-08 idempotency/replay contract where applicable.
- Accepted and rejected event history.
- Retention of submitted identifiers/rejection reasons when references cannot be resolved.
- Derived access state from the latest accepted event only.
- Atomic transaction and per-person serialization for concurrent scans.

Exit gate: each A rule has named tests; PostgreSQL concurrency tests prove that competing requests cannot create contradictory access state; rejected events do not change state.

### Stage 06 — Tracking engine and simulator

Scope:

- Tracking detection API and append-only persistence.
- T01-T06 validation, latest checkpoint derivation, deterministic tie-break, freshness.
- Explicit FRESH, STALE, UNKNOWN, and ambiguity behavior as approved by ADRs.
- Python simulator with reproducible synthetic scenarios.
- Simulator sends events through the REST API and never writes directly to the database.

Exit gate: all T rules have tests, simulator scenarios are reproducible, and tracking events demonstrably do not alter access state.

### Stage 07 — Emergency management

Scope:

- Simulated incident creation.
- Transactionally consistent snapshot of personnel derived as INSIDE, using the owner-approved OD-09 snapshot point and isolation semantics.
- Per-person incident status.
- Valid lifecycle transitions.
- Status history and audit records containing previous/new values.
- E05 wording near incident/personnel status displays.

Exit gate: snapshot consistency, uniqueness, valid/invalid transitions, audit atomicity, and concurrency tests pass.

### Stage 08 — Dashboard and reporting

Scope:

- Database-derived summary metrics.
- Personnel access-state counts.
- Last-detected checkpoint distribution with freshness/unknown distinction.
- Recent access/tracking events and active simulated incidents.
- Filtered reports and safe CSV export.
- Role-based data access.

Exit gate: dashboard metrics match known test datasets; pagination/filter/export and authorization tests pass.

### Stage 09 — Frontend integration

Scope:

- Login.
- Dashboard.
- Personnel management.
- Access monitoring.
- UG tracking.
- Emergency center.
- Reports.
- User management.
- Audit logs.
- Shared API client, error handling, loading/empty/error states, role-aware navigation, responsive design.

The UI must use safe DOM APIs for untrusted data, show a persistent simulation label, use “Last detected checkpoint”, and display the E05 disclaimer where incident status appears.

Exit gate: all required pages consume the API, no sensitive operation depends solely on frontend hiding, and browser/E2E tests pass.

### Stage 10 — DevOps and end-to-end hardening

Scope:

- Formatting, lint, static type checks, unit/integration/concurrency/E2E tests.
- PostgreSQL service in CI.
- Alembic upgrade/downgrade/drift validation.
- Dependency and secret scanning.
- Container hardening and reproducible image builds.
- Compose health/readiness and smoke tests.
- Structured logs and operational runbook.
- Backup/restore procedure with a tested restore.
- Illustrative network documentation, clearly not an actual mine topology.

Exit gate: all applicable CI jobs pass; security findings are triaged; clean-clone startup and recovery steps are evidenced.

### Stage 11 — Release candidate and portfolio release

Scope:

- Full requirement-to-endpoint-to-service-to-test-to-page traceability.
- End-to-end demonstration using synthetic data.
- Known limitations and NOT RUN items disclosed.
- Final README, runbook, architecture, ADRs, test report, and demo documentation.
- Version tag and release notes only after acceptance.

Exit gate: project charter acceptance criteria have evidence; no unresolved critical/high defects; release explicitly remains a simulation prototype.

## 4. Cross-cutting invariants

1. All identities, tags, locations, and events are synthetic.
2. Access state and checkpoint tracking are separate.
3. Tracking events never change access state.
4. Rejected access events never change access state.
5. Required event history is preserved.
6. Concurrent access requests cannot create contradictory state.
7. Incident snapshots reflect a consistent incident-creation point in time.
8. Backend authorization is authoritative.
9. Application incident status does not prove physical safety.
10. Checkpoint detection does not prove live physical location.
11. Every schema change is represented by a reviewed migration.
12. Documentation and tests evolve with the implementation.

## 5. Status vocabulary

- **NOT STARTED** — work has not begun.
- **IN PROGRESS** — implementation or review is underway.
- **BLOCKED** — a dependency, permission, or decision prevents progress.
- **PASS** — acceptance criteria met with evidence.
- **FAIL** — validation executed and did not meet criteria.
- **NOT RUN** — validation has not been executed.

A planned feature is not PASS. A source file existing is not proof that the feature works.
