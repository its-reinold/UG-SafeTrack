# ADR-0003: Tracking Freshness Threshold

- Status: PROPOSED
- Date: 2026-12-16
- Decision owner: Project Owner
- Supersedes: None
- Superseded by: None

## Context

OD-03 leaves the stale threshold and possible per-zone differences open. T04/T06 require a freshness indicator and the values FRESH, STALE, and UNKNOWN. Equal-timestamp handling may additionally yield AMBIGUOUS under ADR-0002.

## Decision drivers

- The freshness rule must be deterministic and testable.
- A prototype must not imply continuous or certified positioning.
- A threshold should be adjustable without a database migration.
- The first release should avoid unnecessary per-zone configuration complexity.

## Options considered

### Option A — One configurable global threshold

Use one setting for all illustrative zones and checkpoints.

### Option B — Per-zone or per-checkpoint threshold

Store a separate threshold for each location. This is more flexible but needs policy ownership and more configuration UX.

### Option C — No stale classification

Return only the timestamp. This does not satisfy T04/T06.

## Proposed decision

Recommend Option A with a proposed initial value of 300 seconds (five minutes), subject to explicit owner approval.

- FRESH: a valid, unambiguous latest detection has age less than or equal to the configured threshold.
- STALE: a valid, unambiguous latest detection is older than the threshold.
- UNKNOWN: no valid tracking event exists.
- AMBIGUOUS: the latest candidate cannot be uniquely ordered under ADR-0002.
- Calculate age using server/database UTC time, not a client-supplied clock.
- Make the threshold configurable as TRACKING_STALE_AFTER_SECONDS.
- Reject or separately flag future-dated detections according to ADR-0006; do not classify them as fresh.

The five-minute value is a recommendation for synthetic demonstration only, not an operational safety threshold.

## Consequences

- No per-zone threshold column is required initially.
- The API must return detected_at, age_seconds, status, and any ambiguity candidates.
- The frontend must label the value as last detected, not current location.
- Changing the threshold affects classification immediately and should be recorded in application configuration documentation.

## Validation requirements

- No event returns UNKNOWN.
- An event exactly 300 seconds old returns FRESH under the proposed inclusive boundary.
- An event older than 300 seconds returns STALE.
- A threshold override changes classification without schema migration.
- An ambiguous latest event remains AMBIGUOUS.
- Tests use an injected clock or fixed timestamps.

## Owner approval

- Approval status: REQUIRED — NOT APPROVED
- Proposed value: 300 seconds
- Approval reference/date: Pending explicit project-owner decision
