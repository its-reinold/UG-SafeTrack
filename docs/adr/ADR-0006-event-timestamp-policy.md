# ADR-0006: Event Timestamp and UTC Policy

- Status: PROPOSED
- Date: 2026-12-16
- Decision owner: Project Owner
- Supersedes: None
- Superseded by: None

## Context

OD-06 leaves timestamp ingestion, timezone normalization, source time, and server receipt time open. Event ordering affects access transitions, tracking freshness, and latest-checkpoint derivation.

## Decision drivers

- Store an unambiguous instant independent of a user's local timezone.
- Distinguish source detection time from server receipt/processing time.
- Avoid trusting client clocks for access-state ordering.
- Reject malformed and materially future-dated timestamps.
- Keep API timestamp formatting interoperable.

## Options considered

### Option A — Naive local timestamps

Simple for a local prototype but ambiguous across machines and daylight-saving boundaries.

### Option B — Timezone-aware UTC instants plus server receipt timestamps

Makes event time explicit and provides a server-side ordering/freshness reference.

### Option C — Server time only

Prevents client clock skew but discards the simulator's source detection time needed for tracking.

## Proposed decision

Recommend Option B, subject to owner approval:

1. PostgreSQL timestamp columns use TIMESTAMPTZ.
2. API timestamps use RFC 3339 / ISO 8601 with an explicit UTC marker or offset.
3. The backend normalizes accepted instants to UTC.
4. Keep source detection time (detected_at) separate from database/server received_at for tracking.
5. Access state transitions are sequenced by server-recorded processing time, not by a client-supplied timestamp.
6. If an access attempt contains a client event time, retain it as source metadata only; accepted event ordering remains server-authoritative.
7. Reject timestamps more than 60 seconds in the future relative to server time; the 60-second tolerance is itself part of this proposal and requires owner approval.
8. Use a single injectable clock abstraction in domain/service tests.

## Consequences

- Event schemas distinguish event/source time and receipt time.
- Tracking freshness uses source detected_at after validation and compares it to server UTC now.
- Access transition ordering cannot be reordered by a stale or malicious client clock.
- API contracts must document accepted timestamp formats and clock-skew errors.

## Validation requirements

- Naive timestamps are rejected.
- Offset-aware timestamps normalize to the same UTC instant.
- Future timestamps beyond the proposed tolerance are rejected.
- Access ordering follows server receipt/processing order.
- Tracking stores both detected_at and received_at.
- Tests use fixed clocks; no timing sleeps.

## Owner approval

- Approval status: REQUIRED — NOT APPROVED
- Proposed future-skew tolerance: 60 seconds
- Approval reference/date: Pending explicit project-owner decision
