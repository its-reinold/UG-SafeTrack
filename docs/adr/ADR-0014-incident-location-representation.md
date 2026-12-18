# ADR-0014: Incident Location Representation for Version 1

- **Decision ID:** OD-05
- **Status:** PROPOSED
- **Date:** 2026-12-18
- **Decision owner:** Project Owner (Owner)
- **Prepared by:** GPT-01 — Implementer
- **Baseline:** `main@70d4623d64d6d7ee84b2776f351fd92897732547`
- **Decision origin:** Open decision explicitly listed in baseline `docs/SPEC.md` §10; current ERD provisionally shows `incidents.location_zone_id`
- **Related prior draft:** Unmerged PR #3 contains ADR-0005 (PROPOSED), which recommends a required zone. This record adds an explicit unknown-location consideration and does not supersede ADR-0005.
- **Supersedes:** None
- **Superseded by:** None

> **Approval boundary:** This record is a proposal for review. It is not ACCEPTED, does not change the approved baseline, and authorizes no implementation. Only the Project Owner may approve, reject, or revise it.

## Context

E01 requires an illustrative incident location. The current logical ERD shows `incidents.location_zone_id` as a proposed reference to the `zones` table, but the baseline explicitly leaves the representation open. The Charter excludes verified operational maps, tunnel coordinates, continuous positioning, and actual mine layouts. No hardware, coordinate source, or physical surveying specification is part of the baseline.

## Requirements and constraints

- Use only synthetic, illustrative site/zone/checkpoint references.
- Avoid exact physical coordinates and any claim of precise or real-time location.
- Do not infer a zone from a tracking event or treat a checkpoint as confirmed incident location.
- Preserve a truthful UNKNOWN/unspecified case rather than guess.
- Keep the current logical model simple and avoid introducing geospatial extensions without a separate scope decision.

## Options considered

### Option A — Reference an illustrative zone through `location_zone_id`

Use the existing `zones` entity for a coarse logical incident area. The reference may be absent when the incident location is not specified, provided the UI shows the value as unknown.

**Advantages:** Matches the existing ERD; normalized and referentially valid; adequate for synthetic incident grouping; avoids coordinates and physical map assumptions.

**Disadvantages:** Zone granularity may be too broad for some demonstrations; null/unknown semantics and the creation workflow must be specified; it cannot represent free-form location detail.

### Option B — Store latitude/longitude or geometry

Add coordinates or a geospatial representation to the incident.

**Advantages:** More granular map display where a validated coordinate system and source exist.

**Disadvantages:** No approved coordinate reference system, map, sensor source, or real mine geometry exists; high risk of implying exact physical location; introduces unsupported technical and safety claims.

### Option C — Store free-form location text

Store a descriptive string rather than a foreign key.

**Advantages:** Flexible and does not require a new location entity.

**Disadvantages:** Values become inconsistent and difficult to validate/filter; may tempt users to enter real mine locations or sensitive information; does not establish a reliable logical relationship.

## Initial Manager recommendation

Recommend **Option A** for the current version: keep `location_zone_id` as the logical reference to an illustrative synthetic zone; allow the location to remain unspecified if the Owner approves incidents with unknown location. When no zone is supplied, the UI must display an explicit unknown/unspecified value and must not infer one.

Do not add coordinates, tunnel geometry, GPS, UWB, BLE, RFID-reader positioning, or any other physical-location source in this version. A future request for more detailed location requires a separate scope review and a versioned ADR.

## Technical consequences

- The ERD/API design must define whether `location_zone_id` is nullable before schema migration.
- A supplied zone must exist in the illustrative dataset and satisfy the approved active/status rule.
- Incident displays and exports must identify the zone as illustrative.
- No geospatial database extension or coordinate attribute is authorized by this proposal.
- A tracking checkpoint may be displayed separately as a last detection, never substituted as incident location.

## Security and privacy risks

- A guessed or real location could disclose sensitive operational context or create false confidence.
- Free text may collect real site details; input and demo-data policy must limit it to synthetic content.
- A zone association must not be described as proof of physical proximity or current position.
- No real company/site information or actual employee data may be included.

## Documents affected

- `docs/SPEC.md`: E01 and incident-location open parameters.
- `docs/ERD.md`: INCIDENTS `location_zone_id` and location relationship.
- `docs/UG-SafeTrack_Project_Charter_v1.0.md`: §§2, 6, 7.4, 9, and 16.
- Future API and dashboard specifications after approval.

## Validation required before implementation

- A valid synthetic zone reference is accepted.
- Unknown/unspecified location is represented explicitly if allowed.
- Invalid references are rejected.
- The UI and generated reports use “illustrative zone” terminology.
- No coordinates or actual mine layout are created or shown.

## Questions requiring Owner decision

1. Is a zone reference sufficient for version 1?
2. Must every incident have a zone, or may `location_zone_id` be absent?
3. Should a site-level reference also be allowed, or is that deferred?
4. Is any free-form supplementary note needed, with strict synthetic-data restrictions?
5. Confirm that coordinate/geospatial representation remains out of scope for this version.

## Review and implementation boundary

- The ADR remains **PROPOSED** until the Owner records an explicit decision and approval reference.
- No ERD/SPEC/Charter baseline file is changed by this ADR. Any accepted decision that changes a baseline requires a versioned document update and a separately reviewed change.
- No application route, ORM model, migration, database table, hardware/sensor specification, or feature is introduced by this documentation task.
- The project remains a synthetic portfolio simulation. This proposal does not establish an affiliation with PT Freeport Indonesia, GBC, or Kucing Liar, and does not claim physical location accuracy or certified real-time safety capability.
