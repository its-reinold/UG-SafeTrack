# ADR-0015: Event Timestamp Storage and Timezone Presentation

- **Decision ID:** OD-06
- **Status:** PROPOSED
- **Date:** 2026-12-18
- **Decision owner:** Project Owner (Owner)
- **Prepared by:** GPT-01 — Implementer
- **Baseline:** `main@70d4623d64d6d7ee84b2776f351fd92897732547`
- **Decision origin:** Open decision explicitly listed in baseline `docs/SPEC.md` §10 and `docs/ERD.md` §§4–5
- **Related prior draft:** Unmerged PR #3 contains ADR-0006 (PROPOSED), including a proposed future-skew tolerance. This record does not adopt that numeric tolerance and does not supersede ADR-0006.
- **Supersedes:** None
- **Superseded by:** None

> **Approval boundary:** This record is a proposal for review. It is not ACCEPTED, does not change the approved baseline, and authorizes no implementation. Only the Project Owner may approve, reject, or revise it.

## Context

Event ordering, tracking freshness, and incident snapshots depend on consistent timestamps. The baseline identifies the timezone/normalization policy as open and lists UTC storage as a proposed default. The Manager direction in this assignment asks to evaluate UTC storage with Asia/Jakarta presentation.

The project has no approved sensor clock or hardware timing model. Source detection time and server ingestion time must remain distinct so that a simulated source timestamp is not confused with when the application received the event.

## Requirements and constraints

- Store an unambiguous instant rather than naive local wall-clock time.
- Keep source event time distinct from server/database ingestion time.
- Use a consistent time basis for ordering and freshness calculations.
- Present user-facing time in `Asia/Jakarta` without changing the stored instant.
- Do not invent clock-skew tolerance values or sensor timing accuracy.
- Never use client wall-clock time as proof of event chronology.

## Options considered

### Option A — Naive local timestamps

Store local date/time values without an explicit offset or timezone.

**Advantages:** Simple to display in a single local environment.

**Disadvantages:** Ambiguous when systems have different timezones; difficult to compare or replay consistently; timezone changes can reinterpret historical values; unsuitable for reliable ordering.

### Option B — UTC instants with explicit source and ingestion timestamps

Normalize offset-aware source timestamps to UTC and separately record a server-generated ingestion timestamp. Render times in the selected presentation timezone.

**Advantages:** Unambiguous instant storage; supports deterministic ordering and audit comparison; separates source claims from trusted receipt time; allows consistent Asia/Jakarta presentation.

**Disadvantages:** Requires strict API parsing and clear handling of missing offsets; client and server display conversions must be consistently tested; source clock quality still needs to be treated as unknown.

### Option C — Server timestamp only

Ignore source timestamps and use only server receive time.

**Advantages:** Avoids relying on producer clocks for ordering.

**Disadvantages:** Loses the original detection time needed by T03/T04; network delay is folded into the displayed time; does not adequately represent when a simulated detection claims to have occurred.

## Initial Manager recommendation

Recommend **Option B**:

1. Persist event instants as timezone-aware UTC values (PostgreSQL `TIMESTAMPTZ` is a candidate physical type, subject to schema approval).
2. Require an explicit UTC marker or offset in API timestamps; normalize to UTC at the application boundary.
3. Retain `detected_at` as the source event timestamp and use a separately generated `ingested_at` for server receipt/ordering.
4. Use server-controlled processing/ingestion time for access-state sequence decisions; a source/client timestamp must not reorder access transitions.
5. Render dashboard and report times using the IANA timezone `Asia/Jakarta`.
6. Do not select a numeric future-clock tolerance in this ADR. Define validation policy only after Owner review and test evidence.

UTC storage and Asia/Jakarta presentation are recommendations, not accepted baseline changes.

## Technical consequences

- API contracts must define offset-aware serialization and parsing.
- Naive timestamps should be rejected or handled through an explicitly approved compatibility rule; the recommended default is rejection.
- Event models need clearly named source and ingestion timestamps; naming must be consistent with OD-02.
- Tests need an injectable clock/fixed instants and must cover equivalent offsets representing the same instant.
- Reports must state their display timezone; persisted values remain UTC.

## Security and privacy risks

- Client-controlled timestamps can be manipulated to reorder or disguise events.
- Timezone conversion bugs can create misleading audit chronology.
- Incorrect system clocks can affect freshness and event ordering; no timing accuracy guarantee is made.
- Timestamp data must not be represented as proof of sensor accuracy or physical location.

## Documents affected

- `docs/SPEC.md`: T03/T04/T06 and the timestamp open parameter.
- `docs/ERD.md`: timestamp columns and event-ordering notes.
- `docs/ARCHITECTURE.md`: future API ingestion boundary.
- `docs/UG-SafeTrack_Project_Charter_v1.0.md`: §§7.3, 7.4, and 11.

## Validation required before implementation

- Offset-aware timestamps representing the same instant normalize consistently.
- Display in `Asia/Jakarta` does not alter the stored UTC instant.
- Source event time and server ingestion time are not conflated.
- Access state follows server-authoritative processing order.
- Tests do not rely on local machine timezone or wall-clock sleeps.
- Future timestamp policy has an Owner-approved tolerance or explicit rejection rule before release.

## Questions requiring Owner decision

1. Approve UTC storage and `Asia/Jakarta` presentation?
2. Approve the proposed `detected_at` plus `ingested_at` distinction?
3. Should naive API timestamps always be rejected?
4. What future-clock/skew validation policy is acceptable? No numeric value is chosen here.
5. Should any other display timezone be configurable, or is `Asia/Jakarta` the only v1 presentation?

## Review and implementation boundary

- The ADR remains **PROPOSED** until the Owner records an explicit decision and approval reference.
- No ERD/SPEC/Charter baseline file is changed by this ADR. Any accepted decision that changes a baseline requires a versioned document update and a separately reviewed change.
- No application route, ORM model, migration, database table, hardware/sensor specification, or feature is introduced by this documentation task.
- The project remains a synthetic portfolio simulation. This proposal does not establish an affiliation with PT Freeport Indonesia, GBC, or Kucing Liar, and does not claim physical location accuracy or certified real-time safety capability.
