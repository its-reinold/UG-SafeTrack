# ADR-0002: Equal Tracking Timestamp Handling

- Status: PROPOSED
- Date: 2026-12-16
- Decision owner: Project Owner
- Supersedes: None
- Superseded by: None

## Context

OD-02 concerns multiple tracking detections with equal detected_at timestamps. The specification explicitly prohibits choosing a winning checkpoint when equal-time events cannot be ordered by an approved policy. Database insertion order or UUID ordering alone does not establish physical event order.

## Decision drivers

- Never invent a current physical location.
- Make latest-detection queries reproducible.
- Preserve every accepted tracking event.
- Expose ambiguity to API consumers rather than silently selecting a checkpoint.

## Options considered

### Option A — Server receipt time as a secondary order

Store a server-generated received_at timestamp. Order first by detected_at and then by received_at. This distinguishes events whose source timestamps match but whose receipt times differ.

### Option B — Always mark equal detected_at events ambiguous

Return AMBIGUOUS whenever the two newest detections share detected_at, regardless of receipt order. This is simple and conservative but discards useful ingestion ordering.

### Option C — Use a device sequence number

Require a trusted per-device monotonic sequence. The current simulator/API contract does not define a trusted device identity or sequence lifecycle.

## Proposed decision

Recommend a two-level rule, subject to owner approval:

1. Persist detected_at as the source detection time and received_at as a server/database-generated receipt time.
2. Select the newest detected_at.
3. If multiple events share that detected_at, use received_at only when it produces one unique latest candidate.
4. If the leading candidates also share received_at, return AMBIGUOUS and provide the candidate checkpoint references. Do not choose by primary key or arbitrary insertion order.
5. Keep all event rows append-only.

The status AMBIGUOUS means the application cannot order the competing detections sufficiently; it does not mean that all candidate locations are physically current.

## Consequences

- tracking_events requires a server-generated received_at field.
- The tracking response needs an explicit status and an ambiguity representation.
- Clients must render AMBIGUOUS without showing one checkpoint as the winner.
- Query ordering is deterministic when a unique receipt-time winner exists.

## Validation requirements

- Different detected_at values select the greatest event time.
- Equal detected_at with distinct received_at selects the unique newest receipt.
- Equal detected_at and equal leading received_at returns AMBIGUOUS.
- No tracking operation changes access events or access state.
- Tests use fixed timestamps and do not depend on wall-clock sleeps.

## Owner approval

- Approval status: REQUIRED — NOT APPROVED
- Approval reference/date: Pending explicit project-owner decision
