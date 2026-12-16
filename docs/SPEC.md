# UG-SafeTrack — Stage 0 Specification

**Status:** Approved baseline for Stage 0 scaffolding  
**Scope:** Simulation prototype only; no operational mine integration  
**Language:** Indonesian for project documentation; English identifiers for code and event values

## 1. Scope and safety boundary

UG-SafeTrack is a portfolio prototype. It must not use internal company information, real personnel records, credentials, actual mine layouts, or production mine infrastructure. All personnel, sites, zones, checkpoints, tag IDs, and events used in tests/demo data must be synthetic.

GBC (Grasberg Block Cave) and Kucing Liar are industry-study references only. This project does not represent an official Freeport system and must not claim that its simulated functions are installed or used at either location.

Stage 0 contains specification, ERD, folder skeleton, PostgreSQL/backend Compose foundation, `GET /health`, one pytest test, and a CI workflow. No business features and no UI are allowed in this stage.

## 2. Terms and event model

| Term | Meaning in this prototype |
|---|---|
| Personnel | Synthetic person record registered in the prototype |
| Tag | Synthetic RFID identifier assigned to a personnel record |
| Checkpoint | Illustrative point that can detect a tag in the simulation |
| Zone | Illustrative logical area containing one or more checkpoints |
| Access event | ENTRY or EXIT attempt; accepted and rejected attempts are retained |
| Tracking event | A tag detection associated with a checkpoint and timestamp |
| Access state | Derived state from accepted ENTRY/EXIT history: `OUTSIDE` or `INSIDE` |
| Last detected checkpoint | Checkpoint recorded by the newest valid tracking event; not proof of current physical position |
| Stale / unknown | Tracking data is too old or unavailable according to a threshold that remains to be configured |
| Incident snapshot | Record of personnel whose derived access state is `INSIDE` when a simulated incident is created |

Access state and tracking location are distinct. A tracking event must not change access state. The UI must never label a checkpoint event as confirmed real-time positioning.

## 3. Approved Access Management rules (A01–A07)

| Code | Condition | Result | Example case |
|---|---|---|---|
| A01 | A scan is submitted with a tag/personnel reference. The personnel record must be active and the tag must be registered and assigned consistently. | Reject an unknown/unassigned tag or inactive personnel; otherwise continue to event-type validation. | An inactive synthetic personnel record scans a known tag: reject and retain the reason. |
| A02 | An `ENTRY` attempt is made and the derived access state is `OUTSIDE`. | Accept the event and, after commit, the derived state becomes `INSIDE`. | A person with no accepted prior entry/exit history (initial derived state `OUTSIDE`) performs ENTRY. |
| A03 | An `EXIT` attempt is made and the derived access state is `INSIDE`. | Accept the event and, after commit, the derived state becomes `OUTSIDE`. | A person previously recorded as inside performs EXIT. |
| A04 | An `EXIT` attempt is made while the derived access state is `OUTSIDE`. | Reject the transaction; do not change the derived access state. | A person already outside scans EXIT. |
| A05 | An `ENTRY` attempt is made while the derived access state is `INSIDE`. | Reject the duplicate ENTRY; do not change the derived access state. | A person enters once, then scans ENTRY again without an accepted EXIT. |
| A06 | An access attempt is rejected by validation (including applicable A01, A04, or A05 failures). | Retain the rejected attempt and a rejection reason; rejected attempts do not alter derived access state. For an unknown tag/personnel, the event record must be storable even when its resolved `tag_id` or `personnel_id` foreign key is unavailable; retain the submitted synthetic tag identifier as raw event data. | An unknown tag submits ENTRY; the rejected attempt is available for audit/review. |
| A07 | An access event is processed, especially when concurrent attempts for the same personnel may occur. | Process the state check and accepted event write atomically; preserve event history and prevent conflicting state transitions. | Two ENTRY requests arrive concurrently for one OUTSIDE person: only one may be accepted. |

### A-rule implementation notes

- The access state is derived from the latest **accepted** access event for that personnel; initial state is `OUTSIDE` when no accepted access event exists.
- A rejected event is retained but is ignored when deriving access state.
- A07 requires a database transaction and per-person serialization/locking. PostgreSQL row-level locking (for example, locking the personnel row before reading state and writing the event) is a candidate implementation, subject to transaction tests.
- The exact tag reassignment lifecycle and whether a personnel record may have more than one historical tag assignment remain open data-model decisions. A01 requires a deterministic active assignment at scan time. The rejected-scan representation must allow a retained event even when tag/personnel resolution fails.

## 4. Approved Tracking rules (T01–T06)

| Code | Condition | Result | Example case |
|---|---|---|---|
| T01 | A tag detection is submitted and must resolve to a registered tag/personnel association and a valid checkpoint. | Accept only a valid, consistent association; reject unknown tags, unknown checkpoints, or inconsistent tag/personnel references. | A registered tag is detected at a registered checkpoint: eligible for recording. |
| T02 | A valid tag detection is accepted. | Create a new tracking event record; do not overwrite earlier detections. | Tag `TAG-DEMO-01` is detected at checkpoint `CP-DEMO-02`; a new event is appended. |
| T03 | A personnel record has one or more valid tracking events. | Derive the last detected checkpoint from the newest event according to event timestamp and a deterministic tie-break policy. If equal-time events cannot yet be ordered by the approved policy, report the result as ambiguous rather than inventing a winner. | Two detections have the same timestamp: the tie-break result is pending policy approval; the system must not silently choose one. |
| T04 | Tracking information is displayed or queried. | Include the detection timestamp and a freshness indication. | Show “last detected at 10:25” plus a freshness label, not just a zone name. |
| T05 | A tracking event is recorded. | Do not create, accept, reject, or modify an ENTRY/EXIT event or access state as a side effect. | A person is detected at a new checkpoint while remaining in the same access state. |
| T06 | No tracking event exists, or the newest event exceeds the configured freshness threshold. | Report `UNKNOWN` when no detection exists or `STALE` when data is too old; never present it as confirmed current location. | A person has an old checkpoint event and no newer detection: show stale data and its timestamp. |

### T-rule parameters that remain open

- T03: the secondary ordering/tie-break field for events with identical detection timestamps has not been selected.
- T04/T06: the freshness/stale threshold and whether thresholds differ by zone or checkpoint have not been selected.
- The timezone and normalization policy for event timestamps must be finalized before implementing event ordering; UTC storage is the proposed default, pending approval.

## 5. Approved Emergency rules (E01–E05)

| Code | Condition | Result | Example case |
|---|---|---|---|
| E01 | A simulated incident is created. | Store a unique incident ID, incident type, illustrative location, creation timestamp, incident status, and creator. | Safety Officer creates a synthetic “incident drill” at a demo zone. |
| E02 | An incident is created and the personnel snapshot is assembled. | Snapshot all personnel whose derived access state is `INSIDE` at the incident-creation point in time. | Three synthetic people are inside at creation; all three receive incident-personnel records. |
| E03 | Personnel are included in an incident snapshot. | Track each person's confirmation/evacuation status independently. Allowed initial status vocabulary: `PENDING_CONFIRMATION`, `SAFE_CONFIRMED`, `EVACUATED`, `UNCONFIRMED`. | One person is marked `SAFE_CONFIRMED`; another remains `PENDING_CONFIRMATION`. |
| E04 | An incident-personnel status changes. | Record the new status, timestamp, and responsible application user; preserve the change history required for audit. | Safety Officer changes a person's status to `EVACUATED`; actor and time are recorded. |
| E05 | Any incident or personnel status is displayed. | Make clear that application status is an information record, not proof of a person's actual physical safety. | `SAFE_CONFIRMED` in the demo must not be represented as machine-verified physical safety. |

### E-rule parameters that remain open

- The incident lifecycle (allowed incident statuses and transitions) has not yet been defined.
- The exact representation of incident location must be finalized (the logical ERD uses a reference to an illustrative zone).
- The source and authority for changing personnel confirmation status must be defined in the future workflow; Stage 0 does not automate those decisions. The audit record must be able to retain previous/new values for each change.

## 6. Required logical entities (12 tables)

The approved Stage 0 logical model contains exactly these 12 application tables:

1. `roles`
2. `users`
3. `personnel`
4. `tags`
5. `mine_sites`
6. `zones`
7. `checkpoints`
8. `access_events`
9. `tracking_events`
10. `incidents`
11. `incident_personnel`
12. `audit_logs`

Their responsibilities and proposed primary/foreign-key relationships are documented in `docs/ERD.md`. Stage 0 does not create these tables in PostgreSQL; it only specifies the logical model. Exact column types, nullable rules, tag reassignment policy, and incident lifecycle must be approved before the first migration.

## 7. Approved five-layer model

| Layer | Name | Responsibility |
|---|---|---|
| L1 | Frontend Web Application | Future browser client using HTML5, CSS3, and vanilla JavaScript |
| L2 | REST API and Backend Services | FastAPI API boundary and backend service hosting |
| L3 | Business Logic and Event Processing | Future validation and processing of access, tracking, and incident events |
| L4 | Database and Persistent Storage | PostgreSQL persistence through SQLAlchemy; schema evolution through Alembic |
| L5 | RFID and Checkpoint Simulation | Future Python-based source of synthetic tag-detection events |

These are logical components, not OSI network layers. See `docs/ARCHITECTURE.md` for the interaction diagram.

## 8. Stage 0 deliverables and exclusions

### Required deliverables

- `docs/SPEC.md`
- `docs/ERD.md`
- `docs/ARCHITECTURE.md`
- Folder skeleton: `backend/`, `frontend/`, `simulator/`, `tests/`, `network/`, `docs/`
- Docker Compose with PostgreSQL and FastAPI backend
- `.env.example`
- FastAPI `GET /health`
- One pytest test for the health endpoint
- GitHub Actions workflow for pytest

### Explicitly excluded

- Business features and business API routes
- Application UI or frontend screens
- RFID event generation/processing implementation
- Business ORM models and database migrations
- Actual mine layout, real personnel data, internal company data, or production connections
- Packet Tracer topology implementation (the `network/` folder is a placeholder)

## 9. Acceptance criteria

Stage 0 is complete only when all applicable checks pass:

1. A clean clone can be prepared without relying on untracked local files.
2. Copy `.env.example` to `.env`.
3. `docker compose up --build` starts PostgreSQL and the backend successfully.
4. `GET http://localhost:8000/health` returns HTTP 200 and `{"status":"ok"}`.
5. `python -m pip install -r requirements-dev.txt` succeeds in a supported Python environment.
6. `python -m pytest -q` passes.
7. GitHub Actions runs the pytest workflow on push and pull request to `main`.
8. `.env` and actual credentials are not tracked in Git. `.env.example` contains only explicitly disposable local-development values/placeholders.
9. No business feature or UI has been introduced.

## 10. Open decisions — must be resolved before relevant business implementation

| ID | Decision | Why it matters |
|---|---|---|
| OD-01 | Tag assignment cardinality and reassignment/history policy | Determines the `personnel`–`tags` relationship and uniqueness constraints |
| OD-02 | T03 deterministic tie-break policy | Determines reproducible latest-event ordering |
| OD-03 | T04/T06 freshness threshold and possible per-zone differences | Determines `FRESH` / `STALE` classification |
| OD-04 | Incident status lifecycle and transitions | Determines allowed updates to `incidents.status` |
| OD-05 | Incident location representation | Determines whether `incidents` references `zones` or a more general location entity/value |
| OD-06 | Timestamp ingestion and timezone policy | Determines event ordering and incident snapshot consistency |
| OD-07 | Audit retention and whether system-generated events may have a null actor | Determines `audit_logs` constraints and retention policy |
| OD-08 | Idempotency, replay protection, and canonical event ordering | Defines safe retry semantics, duplicate/replayed event handling, and stable ordering for ingested access/tracking events |
| OD-09 | Incident snapshot point and isolation semantics | Defines the exact logical point represented by an incident snapshot and the PostgreSQL transaction/isolation behavior required to keep it consistent |

No value for these decisions is silently assumed by this specification. All nine decisions remain open until explicit Project Owner approval is recorded in an ADR.
