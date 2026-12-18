# ADR-0012: T04/T06 Tracking Freshness Threshold Policy

- **Decision ID:** OD-03
- **Status:** PROPOSED
- **Date:** 2026-12-18
- **Decision owner:** Project Owner (Owner)
- **Prepared by:** GPT-01 — Implementer
- **Baseline:** `main@70d4623d64d6d7ee84b2776f351fd92897732547`
- **Decision origin:** Open decision explicitly listed in baseline `docs/SPEC.md` §10 and `docs/ERD.md` §§4–5
- **Related prior draft:** Unmerged PR #3 contains ADR-0003 (PROPOSED), which includes a 300-second candidate. This record does not adopt that value and does not supersede ADR-0003.
- **Supersedes:** None
- **Superseded by:** None

> **Approval boundary:** This record is a proposal for review. It is not ACCEPTED, does not change the approved baseline, and authorizes no implementation. Only the Project Owner may approve, reject, or revise it.

## Context

T04 requires the dashboard/query to show a detection timestamp and freshness indication. T06 requires `UNKNOWN` when no tracking event exists and `STALE` when the newest event exceeds a configured freshness threshold. The baseline deliberately leaves the threshold and any zone/checkpoint variation unset.

A previous unmerged proposal (ADR-0003 in PR #3) mentions 300 seconds as a synthetic-demo candidate. That value is not part of the baseline and has not been approved. This ADR does not carry it forward as a default.

## Requirements and constraints

- Never assume a freshness duration or present an unset threshold as approved.
- Keep freshness evaluation deterministic and testable.
- Allow the Manager/Owner to evaluate a global configuration and optional zone override.
- Keep stale/fresh labels distinct from a claim of current physical location.
- Do not invent sensor sampling intervals, hardware reporting cadence, or service-level performance.
- Preserve `UNKNOWN` for no valid tracking event.

## Options considered

### Option A — One configurable global threshold

Define one application-level freshness duration, configurable outside event rows and shared by all illustrative zones.

**Advantages:** Simplest operating model; consistent user experience; no per-zone schema or configuration surface required; easy to test.

**Disadvantages:** Cannot express different demonstration policies between zones; may be too coarse if the Owner later defines legitimately different zone policies.

### Option B — Global default with optional per-zone override

Require one Owner-approved global threshold and permit a zone-specific override only when explicitly configured. The effective zone value inherits the global value when no override exists.

**Advantages:** Provides a clear default and controlled flexibility; avoids silently assigning a value to every zone; permits a later policy difference without changing event history.

**Disadvantages:** Adds precedence and validation rules; requires zone configuration governance and visibility; can create inconsistent interpretation if overrides are not reviewed.

### Option C — Per-zone value only

Require each zone to define its own threshold.

**Advantages:** No hidden inheritance rule; every zone is explicit.

**Disadvantages:** Creates configuration burden; makes new zones incomplete until configured; lacks a simple system-wide default.

### Option D — No threshold-based label

Show timestamps only and omit FRESH/STALE classification.

**Advantages:** Avoids unsupported threshold assumptions.

**Disadvantages:** Does not fully meet the freshness-label intent in T04/T06; users may misread old observations unless the UI provides a clear equivalent warning.

## Initial Manager recommendation

Recommend **Option B: a configurable global default with an optional per-zone override**, subject to Owner approval. No numeric duration is proposed in this ADR. The Owner must supply the global threshold and determine whether zone overrides are allowed before the FRESH/STALE classification is implemented.

If the required global value is absent, the system must not guess or silently substitute a code default. The exact user-visible handling of “threshold not configured” (for example, a non-classified freshness note) must be agreed before implementation; this ADR does not add a new status value to the baseline vocabulary.

## Technical consequences

- Configuration needs a documented global value and, only if approved, an optional zone override.
- The effective threshold is the zone override when present; otherwise it is the approved global value.
- Threshold changes should be auditable/configuration-controlled and should not rewrite tracking events.
- Freshness age must use a trusted UTC clock and the approved event timestamp policy.
- Any proposed status for “not configured” requires an Owner decision; it is not silently added here.

## Security and privacy risks

- An overly permissive threshold could make old observations look fresh; an overly strict threshold could create misleading stale labels.
- Unauthorized configuration changes could alter dashboard interpretation.
- A stale/fresh label is not proof of actual location, safety, or sensor availability.
- Zone overrides must not encode real operational mine assumptions or data.

## Documents affected

- `docs/SPEC.md`: T04, T06, T-rule parameters, and §10 OD-03.
- `docs/ERD.md`: tracking freshness notes and decisions not finalized.
- `docs/UG-SafeTrack_Project_Charter_v1.0.md`: §§7.3 and 16.
- Future dashboard/API documentation after Owner approval.

## Validation required before implementation

- No event returns UNKNOWN under the approved no-event rule.
- Values at, below, and above the Owner-approved threshold are tested without hard-coded assumptions in this ADR.
- Zone override precedence is tested if Option B is approved.
- A missing threshold never silently falls back to an undocumented duration.
- The UI always shows the source detection time and labels it as last detected, not current position.

## Questions requiring Owner decision

1. Approve global-only configuration or global plus optional per-zone override?
2. What exact threshold value and unit should be used? No value is selected here.
3. Are per-checkpoint overrides prohibited or deferred?
4. How should the dashboard communicate an unset threshold without inventing a new state?
5. Who may change the threshold and how is that change audited?

## Review and implementation boundary

- The ADR remains **PROPOSED** until the Owner records an explicit decision and approval reference.
- No ERD/SPEC/Charter baseline file is changed by this ADR. Any accepted decision that changes a baseline requires a versioned document update and a separately reviewed change.
- No application route, ORM model, migration, database table, hardware/sensor specification, or feature is introduced by this documentation task.
- The project remains a synthetic portfolio simulation. This proposal does not establish an affiliation with PT Freeport Indonesia, GBC, or Kucing Liar, and does not claim physical location accuracy or certified real-time safety capability.
