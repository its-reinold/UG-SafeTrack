# ADR-0010: Tag Assignment Cardinality and Reassignment History

- **Decision ID:** OD-01
- **Status:** PROPOSED
- **Date:** 2026-12-18
- **Decision owner:** Project Owner (Owner)
- **Prepared by:** GPT-01 — Implementer
- **Baseline:** `main@70d4623d64d6d7ee84b2776f351fd92897732547`
- **Decision origin:** Open decision explicitly listed in baseline `docs/SPEC.md` §10; also discussed in `docs/ERD.md` §§1–5
- **Related prior draft:** Unmerged PR #3 contains ADR-0001 (PROPOSED), which recommends a current-assignment pointer plus audit history. This record is a fresh proposal and does not supersede ADR-0001.
- **Supersedes:** None
- **Superseded by:** None

> **Approval boundary:** This record is a proposal for review. It is not ACCEPTED, does not change the approved baseline, and authorizes no implementation. Only the Project Owner may approve, reject, or revise it.

## Context

OD-01 leaves the cardinality and reassignment history of `personnel` and `tags` open. The baseline ERD currently shows `tags.personnel_id` and `assignment_status`, while the specification requires a deterministic active assignment at scan time. Access and tracking events retain both `personnel_id` and `tag_id`; therefore a later reassignment must not rewrite the association captured by an earlier event.

The intended invariant under review is: at any one instant, one tag is assigned to no more than one personnel record, and one active personnel record has no more than one active tag. The Owner must confirm whether that is the required product rule.

## Requirements and constraints

- Preserve append-only access and tracking history and event-time personnel/tag references.
- Enforce a deterministic assignment for accepted scans.
- Keep `tag_uid` unique.
- Do not use real worker identities, tag identifiers, or production records; all examples and fixtures remain synthetic.
- Do not silently add a thirteenth table to the Stage 0 logical model.
- Access state remains derived only from accepted ENTRY/EXIT events; assignment changes and tracking detections must not alter it.

## Options considered

### Option A — Current assignment pointer plus immutable audit history

Keep `tags.personnel_id` as the current assignee. A tag is either ACTIVE with one personnel reference, UNASSIGNED with no personnel reference, or RETIRED with no personnel reference. Record every assignment, unassignment, and reassignment as an append-only audit entry with old/new synthetic personnel references, actor, and time.

**Advantages:** Preserves the existing 12-table logical model; simple lookup of the current assignment; can enforce one active tag per personnel using a partial uniqueness rule; avoids introducing a new business entity in the initial prototype.

**Disadvantages:** Assignment history is reconstructed from audit records rather than represented as a first-class timeline; audit retention and audit-record integrity become dependencies for historical assignment queries; reporting a point-in-time assignment is more complex.

### Option B — Dedicated tag-assignment history entity

Represent each assignment period as its own row, with tag, personnel, start time, end time, and assignment metadata. The current assignment is the active/open period.

**Advantages:** Assignment history is directly queryable; temporal intervals and non-overlap can be validated independently of general audit logs; reassignment is represented as domain data.

**Disadvantages:** Changes the approved 12-table logical model; requires a versioned ERD/SPEC revision and migration design; needs careful interval-overlap and concurrent-write enforcement; creates another relationship for event-time consistency.

### Option C — Permit multiple concurrent tags per personnel

Allow one personnel record to hold several active tags.

**Advantages:** Could support a future multi-tag business requirement without reassignment.

**Disadvantages:** Not required by the baseline; complicates scan resolution, conflicting detections, and uniqueness rules; expands scope without evidence of a need.

## Initial Manager recommendation

Recommend **Option A for the first prototype**, subject to Owner approval, because it preserves the baseline logical entity set while allowing the two active-assignment invariants to be enforced. The recommendation is conditional: if the Owner needs a first-class, independently queryable assignment timeline or audit retention cannot support that purpose, choose Option B and approve a versioned logical-model change before migration.

For Option A, the candidate invariants are:
1. A tag UID is globally unique.
2. An ACTIVE tag has exactly one current personnel reference.
3. A personnel record has at most one ACTIVE tag.
4. A tag can be assigned to at most one personnel record at a time.
5. Reassignment is atomic and records the previous and new assignment.
6. Existing access/tracking rows retain their original `personnel_id` and `tag_id`.

No physical index or database constraint is authorized by this proposal.

## Technical consequences

- The logical model can retain `tags.personnel_id`; the meaning of ACTIVE/UNASSIGNED/RETIRED must be documented.
- Candidate enforcement includes a unique `tag_uid` and a partial unique constraint/index for ACTIVE assignments per personnel.
- Concurrent reassignment must serialize changes to the tag and the affected personnel records.
- If Option B is selected, a new assignment-history entity and corresponding versioned ERD/SPEC changes are required before migration.
- Historical assignment reporting under Option A depends on audit retention and a stable event format.

## Security and privacy risks

- An unauthorized reassignment could misattribute future synthetic scans; backend authorization and an audit trail are required.
- Reassignment race conditions could create duplicate active assignments unless writes are atomic.
- Audit records must not contain credentials or real personal information.
- A tag detection is not proof that the associated person is physically at that location.

## Documents affected

- `docs/SPEC.md`: §3 A01 notes and §10 OD-01.
- `docs/ERD.md`: tag relationship, TAGS constraints, event consistency, and decisions not finalized.
- `docs/UG-SafeTrack_Project_Charter_v1.0.md`: §§7.2, 9, and 16.

## Validation required before implementation

- Concurrent attempts cannot assign one tag to two personnel records.
- A personnel record cannot have two active tags if the one-tag rule is approved.
- Unassigned/retired tags cannot produce accepted access or tracking events.
- Reassignment leaves older access/tracking event references unchanged.
- Every reassignment records actor, time, and previous/new assignment without secrets.
- Rejected unresolved scans remain retainable under A06.

## Questions requiring Owner decision

1. Is the one-active-tag-per-personnel and one-active-personnel-per-tag invariant mandatory?
2. Is audit-backed history sufficient, or is a dedicated assignment-period entity required?
3. Which assignment states and deactivation/retirement transitions should be allowed?
4. May reassignment occur while a personnel record is derived as INSIDE, or must an additional business guard be approved?
5. What audit-retention policy is necessary if Option A is selected?

## Review and implementation boundary

- The ADR remains **PROPOSED** until the Owner records an explicit decision and approval reference.
- No ERD/SPEC/Charter baseline file is changed by this ADR. Any accepted decision that changes a baseline requires a versioned document update and a separately reviewed change.
- No application route, ORM model, migration, database table, hardware/sensor specification, or feature is introduced by this documentation task.
- The project remains a synthetic portfolio simulation. This proposal does not establish an affiliation with PT Freeport Indonesia, GBC, or Kucing Liar, and does not claim physical location accuracy or certified real-time safety capability.
