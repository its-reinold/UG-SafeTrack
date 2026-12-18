# UG-SafeTrack — Architecture Decision Records

**Baseline:** `main@70d4623d64d6d7ee84b2776f351fd92897732547`  
**Index status:** Draft index for Manager review; all listed decisions are **PROPOSED**.  
**Decision authority:** Project Owner only.  
**Scope:** Documentation proposals only; no code, schema, routes, ORM models, hardware, or migrations are implemented.

## Decision provenance

- **OD-01 through OD-07** are open decisions explicitly listed in the baseline `docs/SPEC.md` §10 and further described in `docs/ERD.md`.
- **OD-08 through OD-10** are additional Manager-proposed decisions requested by this assignment. They are **not** listed as original open decisions in the baseline SPEC. The Charter contains general authentication/security and dashboard requirements, but does not define these three detailed architecture choices.
- A file named `manager_master_prompt` was not found in the supplied baseline paths. The recommendations in this ADR set are therefore based on the Manager directions stated in the assignment, not on a separately verified repository file.
- A previous unmerged Draft PR #3 (`docs/phase-01-adr-proposals`) already uses ADR numbers **0001–0009**. It contains overlapping PROPOSED records for OD-01–OD-07 (ADR-0001–ADR-0007) plus other decisions (ADR-0008–ADR-0009). Those files are not present at the specified baseline SHA and are not overwritten. This set uses the next unused numbers, ADR-0010–ADR-0019. The parallel proposals must be reconciled by Manager/Owner; this index does not silently supersede or approve PR #3.
- “Track X” is not defined in the baseline documents or assignment details available for this task. No ADR is classified as Track X until the Manager supplies that mapping.

## ADR register

| ADR | Decision ID | Title | Status | Baseline documents affected | Stage 1 gate | Track X |
|---|---|---|---|---|---|---|
| [ADR-0010](ADR-0010-tag-assignment-cardinality-and-history.md) | OD-01 | Tag assignment cardinality and reassignment history | PROPOSED | SPEC, ERD, Charter | Blocks tag assignment and event-association implementation | Not classified; Track X definition missing |
| [ADR-0011](ADR-0011-tracking-t03-deterministic-tie-break.md) | OD-02 | T03 deterministic tracking event tie-break | PROPOSED | SPEC, ERD, ARCHITECTURE, Charter | Blocks latest-tracking derivation implementation | Not classified; Track X definition missing |
| [ADR-0012](ADR-0012-tracking-staleness-threshold-policy.md) | OD-03 | T04/T06 tracking freshness threshold policy | PROPOSED | SPEC, ERD, Charter | Blocks FRESH/STALE classification until policy and value are Owner-approved | Not classified; Track X definition missing |
| [ADR-0013](ADR-0013-incident-lifecycle-and-reopen.md) | OD-04 | Incident lifecycle, transitions, and reopen procedure | PROPOSED | SPEC, ERD, Charter | Blocks incident lifecycle/status workflow implementation | Not classified; Track X definition missing |
| [ADR-0014](ADR-0014-incident-location-representation.md) | OD-05 | Incident location representation for version 1 | PROPOSED | SPEC, ERD, Charter | Blocks incident-location schema/API contract; does not block unrelated Stage 1 work | Not classified; Track X definition missing |
| [ADR-0015](ADR-0015-event-timezone-and-utc-policy.md) | OD-06 | Event timestamp storage and timezone presentation | PROPOSED | SPEC, ERD, ARCHITECTURE, Charter | Blocks event timestamp ingestion/order/freshness implementation | Not classified; Track X definition missing |
| [ADR-0016](ADR-0016-audit-actor-and-retention-policy.md) | OD-07 | Audit actor identity and retention policy | PROPOSED | SPEC, ERD, Charter | Blocks audit schema, system-actor attribution, and retention/purge implementation | Not classified; Track X definition missing |
| [ADR-0017](ADR-0017-password-hashing-and-session-management.md) | OD-08 | Password hashing, login protection, and session strategy | PROPOSED | ERD, ARCHITECTURE, Charter; SPEC only if promoted | Blocks authentication/session implementation; not an original SPEC OD | Not classified; Track X definition missing |
| [ADR-0018](ADR-0018-dashboard-near-real-time-delivery-channel.md) | OD-09 | Near-real-time dashboard delivery channel | PROPOSED | ARCHITECTURE, Charter; SPEC only if latency/transport requirement is added | Conditional: blocks push/streaming design; basic REST polling can proceed only after Owner confirms scope | Not classified; Track X definition missing |
| [ADR-0019](ADR-0019-ai-insight-governance-and-mode.md) | OD-10 | AI insight: deterministic baseline and optional generative mode | PROPOSED | ARCHITECTURE, Charter; SPEC only if AI insight is added | Does not block core Stage 1; blocks any AI insight feature until separately approved | Not classified; Track X definition missing |

## Stage 1 interpretation

The baseline SPEC says OD-01–OD-07 must be resolved before the **relevant business implementation**. It does not state that every open decision blocks all Stage 1 work. The gate column therefore identifies the affected feature boundary, not a global halt on unrelated foundation work. OD-08–OD-10 are additional proposed gates and require Manager/Owner confirmation before they are incorporated into a formal roadmap.

## Cross-cutting safety and consistency

1. Every ADR remains **PROPOSED**. No recommendation is an Owner decision.
2. Access state remains separate from tracking events, hazard information, and equipment events. Tracking must not mutate ENTRY/EXIT state.
3. Only synthetic identities, sites, zones, checkpoints, tags, and events may be used. No company-internal, real-worker, production, or credential data is permitted.
4. No claim of affiliation with PT Freeport Indonesia, GBC, or Kucing Liar is made. These names remain industry-study references only.
5. No sensor, device, protocol, accuracy, latency, performance, or physical-positioning capability is assumed.
6. A checkpoint/zone or incident status is an application record, not proof of physical location or actual personal safety.
7. No migration, route, ORM model, or feature may be implemented from a PROPOSED ADR.
8. Any accepted change to SPEC, ERD, ARCHITECTURE, or Charter requires explicit Owner approval and a versioned document update; baseline files are not overwritten by this task.
9. HC-03, HC-06, and HC-12 were not supplied in the assignment text or found in the specified baseline documents examined. This index does not invent their contents; Manager/Owner must provide them before claiming full HC-01–HC-12 reconciliation.
10. “Track X” is not defined in the supplied inputs; classification remains open.

## Audit reconciliation status

- **T-R1:** No report or PR explicitly identified as T-R1 was found in the repository PR/Issue search performed for this draft. This is **not** a statement that T-R1 passed or had no findings. The index and ADR set remain draft pending receipt and review of the exact T-R1 report and audited SHA.
- **Related independent QA evidence found:** G02-A report in Draft PR #21 records DC-02 as BLOCKED / NOT_VERIFIED because `docs/ERD.md` allows unresolved rejected access events to have a null checkpoint reference while another ERD statement unconditionally says an access event requires a registered checkpoint. This finding is not an OD-01–OD-10 decision and is not silently changed here; it requires separate Manager/Owner reconciliation before the access-event schema/API is implemented.
- The previous Draft PR #3 proposals (ADR-0001–ADR-0009) are not accepted and must be compared with this set before any consolidated ADR register is promoted.

## Approval workflow

For each ADR, the Owner should explicitly record one of: **ACCEPT**, **REVISE**, or **REJECT**, with approver identity, date, and decision reference. An accepted decision that changes baseline documents must be reflected in new document versions. Until then, the affected implementation gate remains closed.

## Change control

This register is a new draft artifact. It does not change `docs/SPEC.md`, `docs/ERD.md`, `docs/ARCHITECTURE.md`, or the project Charter.
