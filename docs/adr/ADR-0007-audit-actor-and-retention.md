# ADR-0007: Audit Actor Model and Retention

- Status: PROPOSED
- Date: 2026-12-16
- Decision owner: Project Owner
- Supersedes: None
- Superseded by: None

## Context

OD-07 leaves system-generated audit actors and retention policy unresolved. The ERD currently has actor_user_id, which cannot identify a system-generated event without either a nullable user reference or an invented user account.

## Decision drivers

- Retain meaningful actor context for user and system actions.
- Keep audit history append-only at the application level.
- Avoid recording passwords, tokens, or unnecessary personal data.
- Make retention behavior explicit for the synthetic portfolio prototype.

## Options considered

### Option A — Nullable actor_user_id only

Simple, but a NULL actor does not explain whether an event came from the system or was recorded without actor context.

### Option B — Explicit actor type plus optional user reference

Distinguishes USER and SYSTEM actors and permits a check constraint to validate the combination.

### Option C — Dedicated system user row

Avoids nullable actor references but can blur actual human and automated actions.

## Proposed decision

Recommend Option B, subject to owner approval:

- Add actor_type with values USER and SYSTEM.
- USER requires actor_user_id to reference an active or historically valid user record.
- SYSTEM requires actor_user_id to be NULL and an explicit system action/source in the audit details.
- Audit entries include action, target, occurred_at, outcome, request/correlation ID where available, and previous/new values for state changes.
- Audit history is append-only through application behavior; the API exposes no update/delete operation.
- For the prototype, do not automatically purge audit rows. Any future retention purge requires a separate approved retention policy and documented archival process.
- Restrict the application database role from UPDATE/DELETE on audit_logs where practical. Do not claim protection against database-owner tampering.

## Consequences

- The audit schema needs actor_type and a consistency CHECK constraint.
- System-generated events can be attributed without a synthetic human user.
- Retention is simple but the owner must understand that indefinite retention increases database size.
- Sensitive details must be redacted before persistence.

## Validation requirements

- USER actor requires a valid user reference.
- SYSTEM actor requires a NULL user reference and source context.
- Missing actor context is rejected.
- Application endpoints cannot update/delete historical audit rows.
- Audit entries for incident/personnel updates include old/new status, actor, and timestamp.
- Tests confirm that secrets are never placed in audit details.

## Owner approval

- Approval status: REQUIRED — NOT APPROVED
- Proposed prototype retention: No automatic purge
- Approval reference/date: Pending explicit project-owner decision
