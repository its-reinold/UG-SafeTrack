# ADR-0001: Tag Assignment Lifecycle

- Status: PROPOSED
- Date: 2026-12-16
- Decision owner: Project Owner
- Supersedes: None
- Superseded by: None

## Context

OD-01 leaves tag assignment cardinality and reassignment history unresolved. The logical model has one tags table with a nullable personnel reference and an assignment status. Access and tracking events also retain both tag_id and personnel_id. The project currently targets a 12-table logical model.

## Decision drivers

- One physical synthetic tag may be assigned to no more than one personnel record at a time.
- One active personnel record should have at most one active tag unless the owner approves a different rule.
- Reassignment must not rewrite historical event relationships.
- The initial implementation should avoid an extra table unless the project owner requires a full assignment-period ledger.

## Options considered

### Option A — Current assignment pointer plus audit history

Keep tags.personnel_id as the current assigned personnel. Use assignment states ACTIVE, UNASSIGNED, and RETIRED. Record every assignment and reassignment as an append-only audit entry containing previous and new personnel IDs, actor, and timestamp. Access/tracking events keep their own personnel_id and tag_id snapshots.

### Option B — Separate tag_assignments history table

Represent each assignment as a row with assigned_at and unassigned_at. This offers a direct assignment timeline but changes the approved 12-table logical model and requires a separate review of event foreign keys.

### Option C — Allow multiple concurrent tags per personnel

Permit multiple active tag rows for one person. This is more flexible but weakens deterministic scan resolution and needs extra policy for conflicting scans.

## Proposed decision

Recommend Option A for the first prototype, subject to owner approval:

1. tag_uid remains globally unique.
2. assignment_status is restricted to ACTIVE, UNASSIGNED, or RETIRED.
3. ACTIVE requires personnel_id to reference an active personnel record.
4. UNASSIGNED and RETIRED require personnel_id to be NULL.
5. A partial unique index permits at most one ACTIVE tag per personnel.
6. Reassignment runs in one transaction and writes an audit entry with previous/new personnel IDs.
7. Accepted access/tracking event rows retain personnel_id and tag_id as immutable event-time references.
8. The application cannot silently delete or rewrite historical event rows.

This recommendation intentionally does not provide a standalone assignment-period ledger. If the owner requires a queryable assignment timeline independent of audit history, choose Option B and approve the resulting schema change before migration.

## Consequences

- The current 12 logical tables can be preserved.
- Reassignment must serialize updates to the tag and affected personnel rows.
- Audit retention becomes a dependency of assignment history.
- A database partial unique index is PostgreSQL-specific and must be tested against PostgreSQL.
- A later ADR may supersede this proposal if requirements demand full assignment-period history.

## Validation requirements

- Two concurrent attempts cannot assign one tag to two personnel records.
- A personnel record cannot have two ACTIVE tags.
- Unassigned and retired tags cannot produce accepted access or tracking events.
- Reassignment does not alter old access/tracking event personnel_id values.
- The audit entry contains old/new assignment, actor, and timestamp.
- Rejected scans remain retainable when a tag is unresolved.

## Owner approval

- Approval status: REQUIRED — NOT APPROVED
- Approval reference/date: Pending explicit project-owner decision
