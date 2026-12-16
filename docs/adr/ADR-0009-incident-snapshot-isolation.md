# ADR-0009: Incident Snapshot Isolation Point

- Status: PROPOSED
- Date: 2026-12-16
- Decision owner: Project Owner
- Supersedes: None
- Superseded by: None

## Context

OD-09 asks what database point in time defines the personnel snapshot when an incident is created. Access state is derived from accepted access events. Concurrent scans may commit while the incident snapshot is being assembled.

## Decision drivers

- Every incident-personnel row must represent one consistent database view.
- The incident record and its snapshot must commit or roll back together.
- Concurrent access writes must not produce a mixed snapshot.
- The timestamp and isolation semantics must be documented and testable.

## Options considered

### Option A — READ COMMITTED statements

Each query may see a different committed database state. A multi-query snapshot can therefore combine different points in time.

### Option B — REPEATABLE READ transaction

All reads in one transaction use a stable PostgreSQL MVCC snapshot. The incident and its personnel rows can be written atomically.

### Option C — SERIALIZABLE transaction

Provides stronger serializable behavior but may require retry handling for serialization failures and can be more complex than this read-only snapshot needs.

## Proposed decision

Recommend Option B, subject to owner approval:

1. Begin one PostgreSQL transaction at REPEATABLE READ isolation before reading access state for the incident.
2. Establish a single MVCC snapshot with the first database read; record a snapshot timestamp in the incident metadata.
3. Derive each personnel access state from accepted access events visible in that transaction snapshot.
4. Insert the incident and all incident_personnel rows in the same transaction.
5. Commit only after the complete snapshot and required audit entries are written.
6. Any exception rolls back the incident and all snapshot/audit rows.
7. An access event committed after the transaction's snapshot is established is not included; it belongs to a later database view. This boundary must be documented in the API/UI as an application snapshot, not physical safety confirmation.

## Consequences

- Incident creation is a single service-layer unit of work.
- The service must explicitly configure PostgreSQL transaction isolation before its first query.
- The incident row needs a snapshot timestamp separate from any UI display timestamp if those meanings differ.
- The uniqueness constraint on incident_id/personnel_id remains required.
- A later implementation must test concurrent access writes against the PostgreSQL database.

## Validation requirements

- All personnel INSIDE in the transaction snapshot appear exactly once.
- Personnel OUTSIDE in that snapshot do not appear.
- Duplicate incident-personnel rows are prevented by a database unique constraint.
- A concurrent access commit after snapshot establishment does not create a partial/mixed result.
- A failure during snapshot construction leaves no incident or incident-personnel rows.
- Audit records and the incident snapshot commit atomically.

## Owner approval

- Approval status: REQUIRED — NOT APPROVED
- Approval reference/date: Pending explicit project-owner decision
