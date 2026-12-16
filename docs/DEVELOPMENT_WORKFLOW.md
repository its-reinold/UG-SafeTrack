# UG-SafeTrack Development Workflow

**Status:** Repository development policy  
**Scope:** All branches, source code, documentation, tests, migrations, and workflows  
**Project boundary:** Synthetic-data portfolio prototype; not operational mine safety software

## 1. Purpose

This document defines a repeatable engineering process for UG-SafeTrack. Each milestone must be scoped, specified, implemented, tested, reviewed, documented, and integrated before it is marked complete.

A code change is not complete merely because files were generated or committed. Completion requires evidence against explicit acceptance criteria.

## 2. Source of truth

Read the documents relevant to the proposed change:

1. docs/UG-SafeTrack_Project_Charter_v1.0.md — project goals, scope, target roles, requirements, and system boundaries.
2. docs/SPEC.md — A01-A07 access rules, T01-T06 tracking rules, E01-E05 emergency rules, and unresolved Open Decisions.
3. docs/ERD.md — logical entities, relationships, and data-integrity expectations.
4. docs/ARCHITECTURE.md — five-layer architecture and current Stage 0 limitations.
5. docs/adr/ — accepted Architecture Decision Records, when available.

If code and an approved specification/ADR disagree, stop the affected work and document the discrepancy. Do not silently redefine a business rule or Open Decision. A proposed design is not approved until the project owner has explicitly accepted it and the decision is recorded.

## 3. Milestone lifecycle

Every milestone follows this sequence:

1. **Inspect:** verify repository, current branch, HEAD SHA, relevant source, tests, documentation, and CI state.
2. **Specify:** identify requirements, dependencies, business rules, API/data contracts, security impact, and acceptance criteria.
3. **Plan:** list intended file changes and keep the scope independently reviewable.
4. **Implement:** make the smallest coherent change; avoid unrelated refactoring.
5. **Validate:** run targeted tests, the applicable regression suite, static checks, and relevant runtime checks.
6. **Review:** inspect the complete diff, migrations, secrets exposure, and documentation consistency.
7. **Integrate:** open a pull request, wait for required checks/review, and merge using the approved repository process.
8. **Record:** update roadmap status and validation evidence; hand off the next milestone.

Do not begin a dependent milestone while its blocking decisions or prerequisites remain unresolved.

## 4. Branch and commit conventions

Do not normally commit directly to main. Use short-lived, milestone-specific branches.

| Prefix | Use |
|---|---|
| docs/<scope> | Documentation-only changes |
| feat/<scope> | New functionality |
| fix/<scope> | Defect correction |
| test/<scope> | Test-only changes |
| refactor/<scope> | Behavior-preserving restructuring |
| chore/<scope> | Tooling or repository maintenance |
| security/<scope> | Security hardening |

Use Conventional Commit messages, for example:

- docs: add development workflow
- feat: implement personnel registration
- fix: serialize concurrent access scans
- test: cover duplicate entry rejection
- refactor: isolate tracking repository
- chore: update development tooling
- security: enforce protected route permissions

A commit must represent a real, coherent change. Do not create empty commits or artificial contribution activity.

## 5. Pull request requirements

Each pull request must:

- Target main from a scoped branch.
- Explain the problem and intended outcome.
- List changed files and behavior.
- Reference affected FR, A/T/E rules, and ADRs.
- Describe database and API compatibility impacts.
- State exact tests/checks executed and their results.
- Identify checks that could not be run.
- Include documentation changes.
- Disclose known limitations and follow-up work.
- Satisfy the repository pull request template.

Do not merge with failing required checks or unresolved critical/high-severity findings.

## 6. Backend boundaries

The intended dependency direction is:

**API routes -> services -> repositories -> ORM models**

- **API routes:** HTTP concerns, request validation, response mapping, and permission dependencies.
- **Services:** business rules, orchestration, and transaction boundaries.
- **Repositories:** persistence queries and data access; no business policy.
- **ORM models:** database representation, constraints, and relationships.
- **Pydantic schemas:** external request/response contracts.
- **Core/configuration:** environment parsing, security primitives, error mapping, and shared infrastructure.

Access, tracking, and incident business rules belong in backend services, not in route handlers or frontend JavaScript. Keep a modular monolith for v1.0 unless an approved ADR justifies a different architecture.

## 7. Database and migration policy

- Every schema change must be represented by an Alembic migration.
- Review generated migration code manually.
- Test migrations against PostgreSQL, not only SQLite.
- Validate both an empty-database upgrade and the documented rollback/recovery path.
- Run Alembic drift checks when models and migrations are introduced.
- Preserve historical access and tracking events; do not silently overwrite event history.
- Use database constraints for invariants that can be expressed reliably at the database layer.
- Do not create the first business schema until OD-01 through OD-09 have approved resolutions recorded in ADRs.

## 8. API and security policy

- Place business endpoints under /api/v1.
- Use consistent error envelopes and stable business reason codes.
- Enforce authentication and authorization in the backend.
- Use deny-by-default authorization for protected endpoints.
- Validate and normalize untrusted input.
- Store password hashes, never plaintext passwords.
- Keep secrets out of source control and logs.
- Do not use permissive wildcard CORS in a deployed configuration.
- Do not present checkpoint detections as confirmed live physical positioning.
- Do not present application incident status as proof of physical safety.

## 9. Quality gates

Apply gates as their corresponding components are implemented:

| Gate | Validation |
|---|---|
| G1 | Syntax, imports, formatting, lint |
| G2 | Static type checks for typed application code |
| G3 | Unit tests for domain and service behavior |
| G4 | PostgreSQL integration tests for persistence and transactions |
| G5 | Business-rule tests for A01-A07, T01-T06, E01-E05 |
| G6 | Authorization matrix tests for every protected endpoint |
| G7 | Alembic upgrade/downgrade and drift validation |
| G8 | Concurrency, idempotency/replay, and incident snapshot-isolation tests |
| G9 | Docker Compose build, startup, health, and readiness checks |
| G10 | End-to-end tests across simulator, API, database, and frontend |

Do not make future-stage checks blocking before their subject exists. A check must not be labeled PASS unless it was actually executed and its output observed.

## 10. Traceability and documentation

For each capability, update applicable requirements, ADRs, ERD, migrations, API contract, tests, README, runbook, and test report. Keep requirement identifiers stable and connect requirements to implementation and test evidence.

Validation statuses must be explicit: **PASS**, **FAIL**, **NOT RUN**, or **BLOCKED**. Include evidence for PASS and explain the reason for NOT RUN/BLOCKED.

## 11. Rollback and recovery

- Prefer reverting a scoped commit or pull request over force-pushing shared branches.
- Never rewrite shared history without explicit owner approval and a documented recovery plan.
- Database rollback must follow a reviewed migration downgrade or tested restore process.
- A backup is not considered validated until restoration has been tested.
- If a migration is destructive or cannot be safely downgraded, document a forward-fix and recovery plan before deployment.

## 12. Definition of Done

A milestone is complete only when scope and acceptance criteria are satisfied; implementation matches approved specifications and ADRs; relevant and applicable regression tests pass; migrations are reviewed and validated when applicable; security and authorization impacts are reviewed; no secrets or real operational data are introduced; documentation matches implementation; the diff is reviewed; and CI is green with the pull request integrated through the approved process.

## 13. Non-negotiable project boundary

UG-SafeTrack is an independent simulation prototype. All identities, tags, sites, zones, checkpoints, and events must be synthetic and illustrative. The project must not claim to connect to Freeport, an actual underground mine network, real RFID hardware, certified real-time positioning, or operational emergency response.
