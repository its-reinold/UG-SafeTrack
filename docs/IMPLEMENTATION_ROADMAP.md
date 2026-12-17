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

## 2.1 Charter / Roadmap phase-number mapping and authority

The Project Charter phase labels and the Implementation Roadmap milestone labels serve different planning purposes. Keep both labels as written; do not silently renumber or redefine the Charter.

| Project Charter phase (scope authority) | Implementation Roadmap milestone(s) (execution decomposition) | Relationship |
|---|---|---|
| Phase 01 — Foundation | Milestones 00, 00.1, and 00.2 | Repository/platform foundation, governance documentation, and runtime-readiness evidence. |
| Phase 02 — Analysis & Design | Milestone 01 — Architecture and ADR finalization | Design work (use cases, activity diagrams, architecture, ERD, proposed API contracts, wireframes, and owner decisions) is handled in the design/decision milestone. |
| Phase 03 — Backend foundation | Milestones 02 and 03; the personnel-API slice is scheduled in Milestone 04 | The Roadmap decomposes database/backend core and authentication/RBAC/audit into separate dependency-gated milestones. The Charter's personnel-API scope is scheduled within the Roadmap's master-data sequence; this mapping does not expand the Charter scope. |

**Source of authority:** the Project Charter governs approved project scope and Charter phase labels. This Roadmap governs detailed implementation order, dependencies, and milestone exit gates. Explicit Project Owner decisions and accepted ADRs remain necessary before dependent business implementation.

## 3. Current milestone status

### Stage 00 — Stage 0 platform foundation

**Status: PLATFORM FOUNDATION PRESENT; Wave 2 integration candidate remains under Draft review.**

- Canonical review base: `chore/stage-0-governance-and-docs`, SHA `06d5e8b6fe319e66ce57d22e5b67dc7c8a3f93bc`; its review PR remains separate from `main`.
- Latest integration candidate: PR #19, branch `integration/stage0-wave2`, SHA `1b17d5173879f0adb34ebde404c04ee044847bf6`; PR #19 remains OPEN / DRAFT / NOT MERGED.
- Platform Foundation CI run [#49967207606](https://github.com/its-reinold/UG-SafeTrack/actions/runs/49967207606) and Security CI run [#49967207623](https://github.com/its-reinold/UG-SafeTrack/actions/runs/49967207623) succeeded on the exact PR #19 head. These are developer CI results only.
- The platform foundation includes FastAPI liveness/readiness, validated configuration, database session lifecycle, PostgreSQL 17 Compose infrastructure, and Alembic scaffolding without business tables/migrations.
- The PR #19 candidate consolidates structured-log redaction/request-correlation regression coverage and Security CI (Gitleaks, pip-audit, Bandit). It has not been merged into the canonical review base.

**Not implemented / not authorized:** business ORM models, physical business tables, migrations, authentication, RBAC, access/tracking/incident business logic, frontend UI, and simulator behavior.

### Stage 00.1 — Governance and documentation

The Stage 0 documentation is being reconciled against PR #19 as the current integration/evidence candidate. PR #19 is not described as canonical or accepted. Original PRs and QA-owned documentation remain separate review items. Charter scope and phase labels are preserved; the phase-number crosswalk in this Roadmap explains the execution decomposition.

### Stage 00.2 — Platform runtime readiness and security CI

The canonical review base contains separate liveness and database-readiness semantics, a PostgreSQL 17 CI service, and Compose smoke coverage. The PR #19 integration candidate's exact-head Platform CI and Security CI both succeeded. Workflow logs record 34 PostgreSQL-backed tests passing, successful health/readiness responses, and successful Gitleaks, pip-audit, and Bandit jobs.

**Outstanding validation:** Docker Compose execution on the Project Owner's own workstation remains NOT VERIFIED. Independent GPT-02 QA on the exact PR #19 head and Project Owner acceptance remain PENDING. Successful developer CI does not close those gates.

### Stage 01 — Architecture and decision finalization

**Status: BLOCKED pending explicit Project Owner decisions.** OD-01 through OD-09 and ADR-0001 through ADR-0009 remain OPEN / PROPOSED. Current design material is not approval to create a business schema, migration, authentication, RBAC, or business endpoint.

### Stage 02 — Backend core and database

**Status: BLOCKED / NOT STARTED.** This milestone is planned only. Do not create business models, tables, migrations, or seed data until required architecture decisions and Project Owner approvals are complete.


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

**Status: BLOCKED / NOT STARTED.** Authentication, token/session handling, RBAC enforcement, and business audit implementation remain unapproved and must not be introduced from proposal text alone.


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
