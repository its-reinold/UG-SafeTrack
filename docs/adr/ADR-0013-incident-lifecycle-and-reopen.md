# ADR-0013: Incident Lifecycle, Transitions, and Reopen Procedure

- **Decision ID:** OD-04
- **Status:** PROPOSED
- **Date:** 2026-12-18
- **Decision owner:** Project Owner (Owner)
- **Prepared by:** GPT-01 — Implementer
- **Baseline:** `main@70d4623d64d6d7ee84b2776f351fd92897732547`
- **Decision origin:** Open decision explicitly listed in baseline `docs/SPEC.md` §10 and `docs/ERD.md` §§3–5
- **Related prior draft:** Unmerged PR #3 contains ADR-0004 (PROPOSED), which suggests OPEN/CLOSED only and no reopen. This record evaluates the richer lifecycle required by this assignment; the two proposals require reconciliation.
- **Supersedes:** None
- **Superseded by:** None

> **Approval boundary:** This record is a proposal for review. It is not ACCEPTED, does not change the approved baseline, and authorizes no implementation. Only the Project Owner may approve, reject, or revise it.

## Context

E01 requires an incident status, but the baseline does not define the incident-level vocabulary or transition rules. The per-person incident statuses in E03 (`PENDING_CONFIRMATION`, `SAFE_CONFIRMED`, `EVACUATED`, `UNCONFIRMED`) are a separate dimension and must not be conflated with the lifecycle of the incident itself.

The Manager direction in this assignment asks that `OPEN`, `ACTIVE`, `RESOLVED`, and `CLOSED` be evaluated, including a reopen procedure. An earlier unmerged ADR-0004 recommends only OPEN/CLOSED and makes CLOSED terminal. Neither draft is accepted.

## Requirements and constraints

- Keep incident lifecycle separate from each incident-personnel confirmation status.
- Validate transitions on the backend; a free-form status is not acceptable.
- Preserve a complete transition history with actor, time, old/new status, and reason where required.
- Do not equate RESOLVED or CLOSED with proof that all people are physically safe.
- Only authorized synthetic application users may perform human transitions.
- Do not automate evacuation or life-safety decisions.

## Options considered

### Option A — Two-state OPEN/CLOSED lifecycle

Create incidents as OPEN and permit a single transition to CLOSED. CLOSED is terminal.

**Advantages:** Small state machine; straightforward tests and user interface; minimal audit complexity.

**Disadvantages:** Does not distinguish active handling from resolution; does not express a pending closure review; a legitimate reopen requires an undocumented exception or a new incident record.

### Option B — Four-state lifecycle with audited reopen

Create incidents as OPEN, allow ACTIVE handling, then RESOLVED, then CLOSED. Permit a controlled transition back to ACTIVE from RESOLVED or CLOSED with an explicit reason and audit event.

**Advantages:** Makes work-in-progress, resolution, and administrative closure distinct; provides a defined correction/reopen mechanism; makes every transition auditable.

**Disadvantages:** More transitions and permissions to define; requires clear operational meanings for each state; increases test and UI complexity.

### Option C — Free-form lifecycle status

Store arbitrary status strings and let each workflow decide its own transitions.

**Advantages:** Flexible during early exploration.

**Disadvantages:** Weak integrity; inconsistent reporting; difficult authorization and test guarantees; unsuitable as a stable contract.

## Initial Manager recommendation

Recommend **Option B**, subject to Owner approval, with this candidate lifecycle:

- New incident: `OPEN`.
- `OPEN → ACTIVE`: an authorized Safety Officer or other Owner-approved role begins handling.
- `ACTIVE → RESOLVED`: an authorized actor records that the simulated incident workflow has reached its resolution criterion.
- `RESOLVED → CLOSED`: an authorized actor performs administrative closure.
- `RESOLVED → ACTIVE`: reopen when new information invalidates the resolution; require a reason.
- `CLOSED → ACTIVE`: permit only through an elevated, explicitly authorized reopen action with a mandatory reason and complete audit history.

All other transitions are rejected unless separately approved. The four labels describe application workflow only. They do not assert real-world response completion or the physical safety of any person.

## Technical consequences

- The lifecycle vocabulary and transition matrix must be encoded in domain validation and covered by tests after approval.
- A successful transition must update status and append its audit event atomically.
- The audit entry should contain prior/new status, actor, timestamp, and reopen reason when relevant.
- A versioned ERD/SPEC update may be needed to define status and transition metadata; no such change is made here.
- E03 per-person status changes remain independent and must not automatically close an incident.

## Security and privacy risks

- An unauthorized or unreasoned reopen/close can corrupt incident history; authorization and auditable reasons are required.
- A UI label such as CLOSED could be mistaken for proof of evacuation or safety; labels must state that it is an application workflow status.
- Audit data must not store credentials or real personnel data.
- The project must not generate emergency instructions or control physical systems.

## Documents affected

- `docs/SPEC.md`: E01–E05, E-rule open parameters, and §10 OD-04.
- `docs/ERD.md`: INCIDENTS status and audit relationship.
- `docs/UG-SafeTrack_Project_Charter_v1.0.md`: §§7.4, 10, 15, and 16.

## Validation required before implementation

- New incidents start OPEN.
- Every allowed transition succeeds only for an authorized actor.
- Every disallowed transition is rejected without partial state/audit writes.
- RESOLVED/CLOSED reopen requires the approved permission and a non-empty reason.
- Incident-personnel statuses remain independent.
- Tests assert that lifecycle status is an administrative record and never physical-safety evidence.

## Questions requiring Owner decision

1. Approve the four-state vocabulary or prefer OPEN/CLOSED only?
2. What exactly distinguishes RESOLVED from CLOSED?
3. Which roles may activate, resolve, close, or reopen?
4. Should CLOSED incidents be reopenable, or should only RESOLVED incidents be reopened?
5. What reason and audit information must be mandatory for each reopen path?

## Review and implementation boundary

- The ADR remains **PROPOSED** until the Owner records an explicit decision and approval reference.
- No ERD/SPEC/Charter baseline file is changed by this ADR. Any accepted decision that changes a baseline requires a versioned document update and a separately reviewed change.
- No application route, ORM model, migration, database table, hardware/sensor specification, or feature is introduced by this documentation task.
- The project remains a synthetic portfolio simulation. This proposal does not establish an affiliation with PT Freeport Indonesia, GBC, or Kucing Liar, and does not claim physical location accuracy or certified real-time safety capability.
