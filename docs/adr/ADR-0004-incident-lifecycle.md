# ADR-0004: Incident Lifecycle and Transitions

- Status: PROPOSED
- Date: 2026-12-16
- Decision owner: Project Owner
- Supersedes: None
- Superseded by: None

## Context

OD-04 leaves incident-level status values and transitions undefined. The existing per-person incident statuses are separate and must not be confused with the overall incident lifecycle.

## Decision drivers

- The lifecycle must be small enough for the simulation prototype.
- Every transition must be authorized and auditable.
- Invalid transitions must be rejected consistently.
- Closing an incident must not delete its snapshot or status history.

## Options considered

### Option A — OPEN and CLOSED only

An incident starts OPEN and may transition once to CLOSED. CLOSED is terminal.

### Option B — OPEN, ACKNOWLEDGED, RESOLVED, CLOSED

This represents a richer workflow but introduces additional semantics and transition requirements.

### Option C — Free-form status

Allowing arbitrary strings is simple initially but makes validation, reporting, and tests unreliable.

## Proposed decision

Recommend Option A, subject to owner approval:

- Initial incident_status: OPEN.
- Allowed transition: OPEN to CLOSED.
- CLOSED is terminal; reopening requires a separately governed correction process or a new incident record.
- Any invalid transition returns HTTP 409 with a stable business error code.
- A successful transition records actor, prior status, new status, timestamp, and audit context in the same transaction.
- E03 personnel statuses remain their separate approved vocabulary and do not drive incident-level status automatically.

## Consequences

- A CHECK constraint can restrict incident_status to OPEN or CLOSED.
- The service must enforce the transition matrix, not just the allowed values.
- Audit records are required for close operations.
- The frontend needs only active/open and closed states.

## Validation requirements

- New incidents start OPEN.
- OPEN to CLOSED succeeds for an authorized role and creates an audit event.
- CLOSED to CLOSED and CLOSED to OPEN are rejected.
- Unauthorized actors cannot change incident status.
- A failed transition leaves incident and audit tables unchanged.
- Per-person statuses remain independent of incident-level status.

## Owner approval

- Approval status: REQUIRED — NOT APPROVED
- Approval reference/date: Pending explicit project-owner decision
