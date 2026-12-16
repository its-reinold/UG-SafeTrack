# ADR-0008: Event Idempotency and Replay Protection

- Status: PROPOSED
- Date: 2026-12-16
- Decision owner: Project Owner
- Supersedes: None
- Superseded by: None

## Context

OD-08 addresses repeated HTTP submissions from the synthetic simulator. Network retries can submit the same event more than once. Without an idempotency contract, repeated access scans may create duplicate history and repeated tracking detections may inflate counts.

## Decision drivers

- A retry must not create a second logical event.
- Rejected scan attempts must remain auditable and must also be idempotent.
- The same key must not be reused for a different payload.
- The design must work with the existing synthetic simulator/API boundary.

## Options considered

### Option A — Ignore retries

Simple but creates duplicates and makes simulator behavior unreliable.

### Option B — Required idempotency key and payload fingerprint

Allows safe retry behavior and detects conflicting key reuse.

### Option C — Infer duplicates from event content/time

Unsafe because two legitimate detections can have identical content or timestamps.

## Proposed decision

Recommend Option B, subject to owner approval:

1. Require an Idempotency-Key for simulator-originated event POST requests.
2. Scope the key by synthetic event source and event type.
3. Persist the key and a canonical request fingerprint with the event ingestion result.
4. Enforce a unique constraint on event source, event type, and idempotency key.
5. Repeated key plus identical fingerprint returns the original event/result without inserting another event.
6. Repeated key plus different fingerprint returns HTTP 409 with code IDEMPOTENCY_KEY_REUSED.
7. Apply the same rule to accepted and rejected access attempts.
8. Retain idempotency keys for at least as long as their event history; the prototype recommendation is the same retention period as the event row.
9. Do not treat a new key as proof that a physically new scan occurred; the system remains a simulation.

## Consequences

- Access and tracking event persistence need idempotency metadata or a shared ingestion ledger. This choice must be finalized before their migrations.
- The API must document retry responses and conflict behavior.
- Request fingerprinting must use canonicalized validated fields, not raw JSON key order.
- Tests must cover concurrent duplicate requests, not only sequential retries.

## Validation requirements

- Same source/type/key and same payload creates one event.
- Same source/type/key with a different payload returns 409 and does not mutate the original event.
- Concurrent duplicate ENTRY requests create no duplicate accepted transition.
- Rejected unknown-tag attempts remain stored once per idempotency key.
- Different idempotency keys are treated as distinct attempts, subject to the business rules.
- No retry changes access state after the original result is committed.

## Owner approval

- Approval status: REQUIRED — NOT APPROVED
- Approval reference/date: Pending explicit project-owner decision
