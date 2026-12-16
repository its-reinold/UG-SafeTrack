# UG-SafeTrack — Stage 0 Design Consistency Findings

- Assignment: UGST-QA-STAGE0-RECONCILIATION-004
- Reviewed baseline: 8156122dad41a4dc278ba7feac24ccefdf1b67b0
- Review date: 16 December 2026
- Scope: documentation and architecture consistency review; no architecture decision is approved by this report

## Findings

### DC-01 — Architecture document has a stale readiness-endpoint description

- Related document/component: docs/ARCHITECTURE.md
- Exact location: lines 31-32.
- Evidence: The document says database readiness will be introduced later and must remain separate from liveness. The target source already implements GET /ready in backend/app/main.py:42-64; docker-compose.yml:35-44 uses /ready for the backend health check; docs/PLATFORM_FOUNDATION.md:9-13 documents the endpoint; README.md also describes it.
- Inconsistency: The Architecture document describes a pre-readiness state while the canonical target contains a database-backed readiness probe.
- Impact: Readers may misunderstand current endpoint behavior and produce inconsistent setup, test, or deployment assumptions.
- Related OD/ADR: None; this is documentation synchronization, not a new business decision.
- Implementation dependency: None for PR #9; update documentation before treating Stage 0 documentation as internally consistent.
- Recommended resolution: Update docs/ARCHITECTURE.md to distinguish GET /health process liveness from GET /ready database readiness, including the safe 503 behavior.
- Responsible authority: GPT-01 owns the file; Engineering Manager reviews documentation consistency.

### DC-02 — Access checkpoint constraint does not qualify rejected unresolved scans

- Related document/component: docs/ERD.md and docs/SPEC.md A06.
- Exact location: docs/ERD.md lines 78-80, 151, 159-160.
- Evidence: ACCESS_EVENTS allows checkpoint_id to be nullable for an unresolved rejected scan; the table description permits unresolved foreign keys; item 1 explains nullable foreign keys for rejected scans. However, item 2 states without qualification that an access event must reference a registered checkpoint.
- Inconsistency: The unconditional statement conflicts with the rejected-scan retention model. A scan rejected because its checkpoint is unknown must be retainable even when checkpoint_id cannot resolve.
- Impact: A future schema/API implementation could incorrectly reject or fail to persist the very rejected attempts required by A06.
- Related OD/ADR: OD-08 may affect idempotent ingestion, but this finding is primarily the A06 unresolved-reference contract.
- Implementation dependency: Before access_events migration and POST access-event validation.
- Recommended resolution: Clarify that accepted access events require a registered checkpoint; rejected/unresolved attempts may use NULL checkpoint_id while preserving submitted_checkpoint_code and rejection_reason. Ensure the same rule appears in API and ERD constraints.
- Responsible authority: Engineering Manager for consistency review; Project Owner for any policy choice.

### DC-03 — Tag/personnel cross-record consistency is not expressible with the current simple foreign keys alone

- Related document/component: docs/ERD.md, tags, access_events, tracking_events.
- Exact location: docs/ERD.md lines 147, 159, 161.
- Evidence: tags.personnel_id is a provisional association; access and tracking events each store tag_id and personnel_id; ERD explicitly states simple foreign keys do not alone guarantee that the tag is assigned to the same personnel referenced by the event.
- Inconsistency/gap: The required accepted-event invariant is stronger than independent foreign-key validity. A valid tag row and a valid personnel row can still be paired inconsistently without a composite constraint or transactional validation.
- Impact: Incorrect personnel attribution, invalid tracking association, and inconsistent access history.
- Related OD/ADR: OD-01 / ADR-0001.
- Implementation dependency: Tag assignment schema, accepted event validation, and first database migration.
- Recommended resolution: After OD-01 is approved, design a composite relationship or equivalent transactional integrity constraint and test assignment/reassignment concurrency. Do not preselect the physical schema now.
- Responsible authority: Project Owner for OD-01; Engineering Manager for relational design review.

### DC-04 — Event timestamp semantics and deterministic ordering remain incomplete

- Related document/component: docs/ERD.md, docs/SPEC.md T03/T04/T06, access and tracking event contracts.
- Exact location: docs/ERD.md lines 82, 92, 165-167 and docs/SPEC.md sections 3-5.
- Evidence: The logical model defines access_events.event_at and tracking_events.detected_at but does not finalize timezone, source-vs-received semantics, or canonical ingestion order. T03 requires a deterministic tie-break and says unresolved equality is ambiguous.
- Inconsistency/gap: Without a timezone-aware timestamp and explicit received/processing-time contract, event ordering and freshness may differ across clients or clocks. A UUID alone must not be treated as source chronology.
- Impact: Non-reproducible latest-checkpoint derivation, incorrect freshness age, and access-state ordering ambiguity.
- Related OD/ADR: OD-02 / ADR-0002 and OD-06 / ADR-0006; OD-08 / ADR-0008 for replay and canonical order.
- Implementation dependency: Before event ingestion schemas, indexes, API validation, or derived-state queries.
- Recommended resolution: Obtain explicit approval for source time, server receipt time, timezone normalization, skew handling, and tie behavior. Keep AMBIGUOUS behavior until deterministic rules are approved.
- Responsible authority: Project Owner; Engineering Manager coordinates cross-cutting contracts.

### DC-05 — A07 concurrency strategy is a candidate, not an approved/tested contract

- Related document/component: docs/SPEC.md A07; docs/ERD.md constraint 5; docs/DEVELOPMENT_WORKFLOW.md quality gates G4/G8.
- Exact location: docs/SPEC.md A07 implementation notes; docs/ERD.md lines 162-163; docs/DEVELOPMENT_WORKFLOW.md quality gate table.
- Evidence: The specification requires state check and accepted event write to be atomic and serialized per person. A PostgreSQL row lock is described as a candidate implementation. The workflow requires PostgreSQL integration and concurrency/idempotency tests, but Stage 0 contains no business service or such tests.
- Gap: The transaction boundary, lock scope, rejected-attempt persistence, retry policy, and expected concurrent outcomes are not yet an approved executable contract.
- Impact: Two concurrent ENTRY/EXIT attempts could otherwise create contradictory derived access state or duplicate history.
- Related OD/ADR: OD-08 / ADR-0008 for retry/replay; OD-06 / ADR-0006 for timestamp ordering.
- Implementation dependency: Before access engine implementation and access_events migration.
- Recommended resolution: Specify lock key, transaction boundary, accepted/rejected write behavior, duplicate handling, retry behavior, and a PostgreSQL race-test matrix before coding.
- Responsible authority: Project Owner for policy and OD approval; Engineering Manager for transaction architecture.

### DC-06 — E02 incident snapshot isolation boundary is unresolved

- Related document/component: docs/SPEC.md E02; docs/ERD.md incidents and incident_personnel.
- Exact location: docs/ERD.md constraint 9 and OD-09; docs/SPEC.md E02.
- Evidence: The requirement is to snapshot personnel whose derived access state is INSIDE at incident creation. ERD requires a consistent snapshot but leaves transaction/isolation strategy open. ADR-0009 in Draft PR #3 proposes REPEATABLE READ but is explicitly PROPOSED / NOT APPROVED.
- Gap: There is no approved point-in-time definition or transaction boundary for concurrent access writes.
- Impact: A snapshot could combine different database views or omit/include personnel unpredictably during concurrent scans.
- Related OD/ADR: OD-09 / ADR-0009; interaction with A07 and OD-06.
- Implementation dependency: Before incident-personnel schema, incident creation service, and E02 tests.
- Recommended resolution: Obtain Owner approval of the snapshot point and isolation strategy; test concurrent access commits, atomic rollback, unique snapshot rows, and audit atomicity on PostgreSQL.
- Responsible authority: Project Owner; Engineering Manager for transaction design.

### DC-07 — Endpoint-level RBAC matrix is a proposal, not an approved project contract

- Related document/component: Charter roles, API/security policy, Draft PR #3 Phase 01 review.
- Exact location: docs/UG-SafeTrack_Project_Charter_v1.0.md requirements and roles; Draft PR #3 docs/PHASE_01_OWNER_DECISION_REVIEW.md section “Role and permission matrix proposal”.
- Evidence: The separate PR #3 proposal includes Administrator, Safety Officer, Supervisor, Viewer, and Simulator permissions, but explicitly marks the matrix BLOCKED pending owner approval. The PR #9 target has no approved endpoint-level permission matrix.
- Gap: The project has role names and proposed capability permissions, but no approved per-endpoint/action matrix with deny-by-default expectations and test identifiers.
- Impact: Future routes may be inconsistently authorized or depend only on frontend hiding.
- Related OD/ADR: Cross-cutting security contract in Draft PR #3; no accepted ADR evidence.
- Implementation dependency: Before authentication, protected API routes, audit endpoints, and Phase 03.
- Recommended resolution: Review and approve endpoint-by-endpoint read/create/update/deactivate/export/ingest permissions, actor types, and default-deny behavior; turn each matrix row into a backend authorization test.
- Responsible authority: Project Owner for security policy; Engineering Manager for contract review.

### DC-08 — API contract and package-level integration contract are not present in the PR #9 target baseline

- Related document/component: docs/IMPLEMENTATION_ROADMAP.md Stage 01; project charter Phase 02; API architecture.
- Exact location: Charter Phase 02 deliverables; roadmap Stage 01 exit gate; repository tree at target commit.
- Evidence: The charter lists an API contract as a Phase 02 deliverable. The roadmap requires API/data contracts to be mutually consistent. The target repository tree contains SPEC, ERD, architecture, platform and workflow documents, but no dedicated API contract document or approved endpoint schema. PR #3 contains proposals for /api/v1, error envelopes, pagination, and package boundaries, all still PROPOSED.
- Gap: Request/response schemas, status codes, error codes, pagination/cursor semantics, idempotency headers, and route-level permission dependencies are not approved as a single contract.
- Impact: Backend, simulator, and future frontend can implement incompatible interfaces.
- Related OD/ADR: OD-08 / ADR-0008 for event ingestion retries; cross-cutting contract proposals in Draft PR #3.
- Implementation dependency: Before business API implementation and Phase 03 acceptance.
- Recommended resolution: Create/review a versioned API contract and link every route to requirements, service, authorization rule, test, and error response. Do not infer approval from the proposal document.
- Responsible authority: Engineering Manager coordinates; Project Owner approves policy and scope.

### DC-09 — Network folder roadmap ownership and deliverable criteria are unspecified

- Related document/component: network/README.md, project charter scope, implementation roadmap.
- Exact location: network/README.md (entire placeholder); no owner or acceptance entry found in the target roadmap/charter.
- Evidence: The folder only reserves space for logical network diagrams and Cisco Packet Tracer files and warns not to represent an actual mine network. No accountable owner, scope boundary, deliverable, or review gate is recorded.
- Gap: The roadmap does not establish who owns network artefacts or how they are reviewed against the synthetic-only boundary.
- Impact: Network work can be omitted, duplicated, or mistaken as a real production topology.
- Related OD/ADR: No OD number assigned in existing sources; do not invent an OD.
- Implementation dependency: Not a prerequisite to database migration unless an API/network integration dependency is introduced; it is a documentation/roadmap ownership gap.
- Recommended resolution: Engineering Manager assigns an owner and defines whether the folder is documentation-only, its artefacts, synthetic-only rules, and acceptance evidence. Keep real mine topology and operational connectivity excluded.
- Responsible authority: Project Owner assigns ownership; Engineering Manager records roadmap scope.

## Confirmed design invariants

The review also confirmed several important separation rules that must be preserved:

1. Access events represent ENTRY/EXIT attempts, including accepted and rejected results; tracking events represent accepted checkpoint detections and are append-only.
2. Rejected access attempts must retain submitted identifiers and rejection reason even when resolved foreign keys are null.
3. Tracking detections must never alter derived access state.
4. Application status and last checkpoint are administrative/simulation information, not proof of physical safety or current physical location.
5. The logical ERD is not a physical schema; there are no business tables or migrations at the reviewed target.

These are existing specification rules, not new decisions by GPT-02.

## Cross-document and repository notes

- docs/ARCHITECTURE.md still says GET /ready will be introduced later, while backend/app/main.py and docs/PLATFORM_FOUNDATION.md already document it (DC-01).
- docs/ERD.md has the unresolved-checkpoint wording conflict (DC-02).
- docs/adr/README.md in target baseline lists OD-01 through OD-09 as open. The numbered ADR proposals are in separate Draft PR #3 and are not accepted or merged into the reviewed target.
- PR #3 and PR #8 were inspected only for governance/status separation. Neither was modified.
- No database migration, business route, or business model was created by GPT-02.

## Decision status

Every finding above is a review observation or recommendation. No proposed resolution has been approved by GPT-02. Owner-dependent items remain blocked pending explicit Project Owner decision.