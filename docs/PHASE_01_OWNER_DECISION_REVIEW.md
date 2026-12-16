# Phase 01 — Owner Decision Review

**Status:** PROPOSED — explicit Project Owner approval is required before dependent database/business implementation.  
**Date:** 16 December 2026  
**Scope:** Architecture proposals only. No proposal in this document is ACCEPTED.

## Decision register

| Open decision | Proposed ADR | Recommendation summary | Required owner action |
|---|---|---|---|
| OD-01 Tag assignment lifecycle | ADR-0001 | One current active tag per personnel; preserve event-time references and reassignment audit | Approve Option A or request assignment-history table |
| OD-02 Equal tracking timestamps | ADR-0002 | Use server receipt time as secondary ordering; exact remaining ties become AMBIGUOUS | Approve ambiguity behavior |
| OD-03 Tracking freshness | ADR-0003 | Global configurable threshold; propose 300 seconds for synthetic demo only | Approve threshold or provide another value |
| OD-04 Incident lifecycle | ADR-0004 | OPEN to CLOSED; CLOSED terminal | Approve statuses/transitions |
| OD-05 Incident location | ADR-0005 | Required synthetic zone reference; no coordinates | Approve zone granularity |
| OD-06 Event timestamps | ADR-0006 | Timezone-aware UTC; distinguish source and receipt time; propose 60-second future skew | Approve timestamp contract and skew |
| OD-07 Audit actor/retention | ADR-0007 | USER/SYSTEM actor type; no automatic purge in prototype | Approve actor model and retention |
| OD-08 Idempotency/replay | ADR-0008 | Required idempotency key, canonical fingerprint, conflicting reuse returns 409 | Approve key scope and retention |
| OD-09 Incident snapshot point | ADR-0009 | One REPEATABLE READ transaction and a recorded MVCC snapshot point | Approve isolation/point-in-time semantics |

All nine ADRs remain PROPOSED until the owner explicitly accepts or rejects them. Silence, a green CI run, or a recommendation from an agent is not approval.

## Cross-cutting contracts proposed for Stage 01

These proposals also require Project Owner approval before dependent APIs or schema are considered final.

### Backend package boundaries

Keep a modular monolith. Proposed package responsibilities:

- core: configuration, error mapping, logging, security primitives.
- api/v1: route handlers, request/response schemas, dependencies.
- services: business orchestration and transaction boundaries.
- repositories: persistence queries only.
- models: SQLAlchemy ORM models and database constraints.
- db: engine, session lifecycle, metadata, migrations.

Dependency direction: API routes → services → repositories → ORM models → PostgreSQL. Domain rules must not import FastAPI request objects or frontend modules. Repository functions must not commit transactions or construct HTTP responses.

### API versioning and error envelope

- Business endpoints use the /api/v1 prefix.
- Keep the existing /health and /ready infrastructure probes outside the business API version prefix.
- Proposed error shape: {"error":{"code":"STABLE_MACHINE_CODE","message":"Safe user-facing message","details":{},"request_id":"correlation-id"}}.
- Do not return stack traces, SQL text, credentials, internal hostnames, or raw driver messages.
- Validation, authentication, authorization, conflict, not-found, and unexpected errors use consistent status/code mapping.

### Pagination and ordering

- Proposed default page size: 50; maximum: 100.
- Prefer cursor/keyset pagination for append-only event history using an immutable stable ordering key, such as received_at plus event primary key.
- Use deterministic ordering for every paginated endpoint.
- Do not rely on an unstable offset-only page when new events are being inserted.
- Return next_cursor and has_more; do not calculate expensive total counts unless a requirement needs them.

### Role and permission matrix proposal

Legend: C=create, R=read, U=update, D=deactivate/manage. No hard delete of historical event or audit records. Simulator is a machine producer, not one of the four human roles.

| Capability | Administrator | Safety Officer | Supervisor | Viewer | Simulator |
|---|---|---|---|---|---|
| Users/roles | C/R/U/D | — | — | — | — |
| Synthetic personnel and master data | C/R/U/D | R | R | — | — |
| Access/tracking event history | R | R | R | — | — |
| Access/tracking event ingestion | — | — | — | — | POST with source authentication and idempotency |
| Incident create/close | R | C/U | R summary | — | — |
| Incident-personnel status update | — | U | — | — | — |
| Reports/export | R | R | R | dashboard aggregates only | — |
| Audit logs | R | R for authorized incident context | — | — | write via application service only |

The Viewer role is proposed as aggregate-only. The Administrator is proposed to manage accounts/master data but not to mark incident personnel SAFE_CONFIRMED or EVACUATED; those updates remain Safety Officer actions. These are policy proposals, not current permissions.

### Transaction boundary proposals

- A07 access processing: lock the personnel row with PostgreSQL SELECT FOR UPDATE, then re-read the latest accepted event and validate ENTRY/EXIT under the lock. Persist the accepted/rejected attempt in the same transaction. Unknown/unresolved tag attempts still need a raw rejected-event representation.
- E02 incident snapshot: use the REPEATABLE READ unit of work proposed in ADR-0009 and commit the incident, snapshot rows, and related audit records atomically.

### Synthetic seed-data boundary

- Use deterministic synthetic fixtures for automated tests.
- Optional demo seed data must be isolated to development/demo environments and idempotent.
- Do not seed a default administrator password or publish working credentials.
- All names, personnel codes, tag UIDs, site/zone/checkpoint codes, and incident data must be invented test values.
- Never import real employee, operational mine, or production RFID data.

## Approval protocol

For each ADR and cross-cutting proposal, the Project Owner should explicitly respond with ACCEPT, REJECT, or REVISE and identify the ADR/section. Agents must then update the ADR status and record the approval reference. Until that happens, do not create a business migration or implement dependent business behavior.

## Current blockers

- OD-01 through OD-09: BLOCKED pending explicit owner approval.
- Role/permission matrix: BLOCKED pending owner approval.
- API error/pagination/package conventions: BLOCKED pending owner approval.
- Physical business schema and initial Alembic migration: BLOCKED.
- Business authentication/RBAC, access/tracking/incident services: BLOCKED.
