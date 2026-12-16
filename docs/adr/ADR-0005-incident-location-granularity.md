# ADR-0005: Incident Location Granularity

- Status: PROPOSED
- Date: 2026-12-16
- Decision owner: Project Owner
- Supersedes: None
- Superseded by: None

## Context

OD-05 asks whether a simulated incident should reference a site, zone, checkpoint, or another location representation. The system is limited to illustrative synthetic geography and must not store real mine coordinates or layouts.

## Decision drivers

- Align with the existing logical ERD.
- Avoid claims of precise or physical location.
- Keep the incident API and snapshot model simple.
- Validate that the referenced location belongs to the illustrative site hierarchy.

## Options considered

### Option A — Site-level location

Easy to model but too broad for the incident demonstration.

### Option B — Zone-level location

Uses the existing zones table and provides an illustrative logical area without implying physical coordinates.

### Option C — Checkpoint-level location

More granular but may falsely suggest the incident location was measured by an actual reader.

### Option D — Free-form text

Flexible, but prone to inconsistent values and difficult referential validation.

## Proposed decision

Recommend Option B: incidents reference one synthetic zone through location_zone_id. Require the reference for incident creation in the first prototype. Do not add coordinates, tunnel geometry, or real mine naming. The UI must label the value as an illustrative zone.

If the owner requires incidents with unknown location, the schema/API must explicitly support a nullable zone and a visible UNKNOWN state; do not substitute a guessed zone.

## Consequences

- Keep the proposed zones foreign key in incidents.
- Incident creation validates that the zone exists and is active.
- No physical map or checkpoint triangulation is implied.
- Location filters and reports use the zone relationship only.

## Validation requirements

- A valid synthetic zone is accepted.
- An unknown or inactive zone is rejected.
- Cross-site or invalid references are rejected according to the approved site model.
- The incident screen uses “illustrative zone” wording.
- No coordinate or real mine-layout field is introduced.

## Owner approval

- Approval status: REQUIRED — NOT APPROVED
- Approval reference/date: Pending explicit project-owner decision
