# ADR-0016: Audit Actor Identity and Retention Policy

- **Decision ID:** OD-07
- **Status:** PROPOSED
- **Date:** 2026-12-18
- **Decision owner:** Project Owner (Owner)
- **Prepared by:** GPT-01 — Implementer
- **Baseline:** `main@70d4623d64d6d7ee84b2776f351fd92897732547`
- **Decision origin:** Open decision explicitly listed in baseline `docs/SPEC.md` §10 and `docs/ERD.md` §§3–5
- **Related prior draft:** Unmerged PR #3 contains ADR-0007 (PROPOSED), which also considers USER/SYSTEM actor types and retention. This record is a fresh proposal and does not supersede ADR-0007.
- **Supersedes:** None
- **Superseded by:** None

> **Approval boundary:** This record is a proposal for review. It is not ACCEPTED, does not change the approved baseline, and authorizes no implementation. Only the Project Owner may approve, reject, or revise it.

## Context

The baseline `audit_logs` table contains `actor_user_id`, while OD-07 asks whether system-generated events may have a null user actor and what retention policy applies. An automated process is not a human user; creating a fake user account for it would make attribution misleading. The Charter expects important actions to be traceable, while the project must avoid logging secrets or unnecessary personal information.

No retention duration is selected by the baseline. This ADR must not set one.

## Requirements and constraints

- Preserve the distinction between a human application user and a system-originated action.
- Retain action, target, and event time with enough structured context for review.
- Keep audit records append-only from the application perspective.
- Do not log passwords, session tokens, access/refresh tokens, or real employee information.
- Define retention governance without choosing a numeric duration.
- Do not create fake user identities to represent background services.

## Options considered

### Option A — Nullable `actor_user_id` only

Allow `actor_user_id` to be NULL for system-generated events and infer the source from the action/details.

**Advantages:** Minimal change to the ERD; supports events without a human actor.

**Disadvantages:** NULL is ambiguous; it does not distinguish a system actor from missing attribution; downstream audit queries need heuristics.

### Option B — Explicit actor kind plus optional user reference

Add an explicit actor-kind discriminator (for example USER or SYSTEM), keep `actor_user_id` for USER actions, and require a stable non-secret system source identifier for SYSTEM actions.

**Advantages:** Clear attribution; avoids fake human accounts; permits validation of the actor/reference combination; supports separate user/system audit views.

**Disadvantages:** Requires a versioned logical-model update; actor type and system identity rules must be governed; more fields and constraints.

### Option C — Dedicated service-account user rows

Represent each automated actor as a normal row in `users`.

**Advantages:** Reuses the current user foreign key and authorization/audit lookup patterns.

**Disadvantages:** Blurs human and machine identities; risks granting login-capable privileges to service identities; complicates credential lifecycle and user reporting.

## Initial Manager recommendation

Recommend **Option B**, subject to Owner approval. A user-generated entry should identify the application user; a system-generated entry should identify an explicit system actor/source and must not invent a person or require a fake login account. The exact column names and allowed actor kinds require versioned ERD review.

For retention, recommend a documented, Owner-approved retention schedule with purpose-based categories, controlled archival, restricted audit access, and a documented deletion/legal-hold process. **No retention duration, purge interval, or archive period is selected in this ADR.** Until the Owner chooses the policy, no automatic purge job should be designed or enabled.

Audit entries should be immutable through ordinary application routes. Any exceptional correction or deletion must be privileged, justified, traceable, and governed by the approved retention policy.

## Technical consequences

- The ERD may need actor-kind and system-source metadata; exact physical columns are not selected here.
- Actor type and actor reference must be validated as one consistent combination.
- Audit writes for critical state transitions should be in the same transaction as the business change.
- Retention handling must distinguish active audit data, archive, and authorized disposal without silently deleting evidence.
- Audit access should be least-privilege and itself auditable.

## Security and privacy risks

- NULL-only attribution can hide whether an event was automated or unattributed.
- Fake service users can create privilege confusion and credential exposure.
- Audit logs can become a credential or personal-data leak if details are not allowlisted/redacted.
- Excessive retention increases exposure; insufficient retention may remove necessary evidence. The Owner must balance these before implementation.
- Privileged deletion/retention actions require their own audit trail.

## Documents affected

- `docs/SPEC.md`: E04 and §10 OD-07.
- `docs/ERD.md`: AUDIT_LOGS actor relationship, details, and retention notes.
- `docs/UG-SafeTrack_Project_Charter_v1.0.md`: §§4, 11, 12, and 16.
- Future audit/security policy and implementation documentation.

## Validation required before implementation

- USER actor records resolve to a valid user reference.
- SYSTEM actor records are distinguishable and do not impersonate a person.
- Critical business change and audit write commit atomically.
- No secrets are present in audit fixtures or serialized details.
- Retention/archival actions require approved policy and are themselves traceable.
- No automated purge runs before Owner approval of the schedule.

## Questions requiring Owner decision

1. Approve explicit USER/SYSTEM actor typing?
2. What stable identifier should represent a system actor?
3. Which audit events and fields are mandatory?
4. What retention duration, archive strategy, and deletion/legal-hold procedure should apply? No duration is proposed here.
5. Which roles may read, export, archive, or dispose of audit records?

## Review and implementation boundary

- The ADR remains **PROPOSED** until the Owner records an explicit decision and approval reference.
- No ERD/SPEC/Charter baseline file is changed by this ADR. Any accepted decision that changes a baseline requires a versioned document update and a separately reviewed change.
- No application route, ORM model, migration, database table, hardware/sensor specification, or feature is introduced by this documentation task.
- The project remains a synthetic portfolio simulation. This proposal does not establish an affiliation with PT Freeport Indonesia, GBC, or Kucing Liar, and does not claim physical location accuracy or certified real-time safety capability.
