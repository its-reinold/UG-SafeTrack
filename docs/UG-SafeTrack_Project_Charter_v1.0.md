# UG-SafeTrack Project Charter

**Document ID:** UGS-DOC-001  
**Version:** 1.0  
**Status:** Initial baseline — planning  
**Last updated:** 13 December 2026  
**Project type:** Individual portfolio project  
**Repository:** https://github.com/its-reinold/UG-SafeTrack

---

## 1. Project identity

| Item | Definition |
|---|---|
| Project name | UG-SafeTrack |
| Full name | Underground Mine Integrated Personnel, Access & Safety Monitoring System |
| Category | Integrated web-based information system |
| Domain | Underground mining technology, software engineering, networking, IoT simulation, cybersecurity |
| Primary outcome | A demonstrable, documented, and testable portfolio prototype |
| Reference context | Underground mining; GBC (Grasberg Block Cave) and Kucing Liar are industry-study references |

## 2. Executive summary

UG-SafeTrack is an independent software portfolio project designed to demonstrate how a web-based information system can integrate personnel records, underground access events, checkpoint-based tracking events, and emergency-incident information.

Version 1.0 will use synthetic personnel records, an illustrative underground site/zone/checkpoint model, and simulated RFID scan events. It will not connect to Freeport or any live mine infrastructure. This is a learning and demonstration prototype, not a certified mine-safety system, an emergency-response system, or a substitute for approved mine operating procedures.

## 3. Background and problem statement

Underground environments create information and communication challenges that differ from surface operations. A monitoring application must distinguish a person's access state from the latest location-related event recorded for that person. It must also communicate data freshness and uncertainty clearly.

**Main problem statement**

> How can an integrated information system manage underground personnel records, validate and retain entry/exit events, show the latest detected checkpoint for each person, and organize personnel confirmation information during a simulated incident?

The prototype addresses six design problems:

1. Personnel records need a consistent, centralized source.
2. Entry and exit transactions need validation and traceable history.
3. Tag detections need to be linked to registered personnel and checkpoints.
4. Supervisors need a consolidated view of personnel and recent events.
5. A simulated incident needs a recorded personnel snapshot and individual confirmation status.
6. Sensitive actions need role-based authorization and audit history.

These are problems explored by this project, not claims that a particular mine currently has these deficiencies.

## 4. Project objectives

- Build centralized personnel management.
- Record and validate simulated underground entry and exit transactions.
- Record checkpoint-based tracking events and derive each person's latest detected checkpoint.
- Present personnel, access, tracking, and incident information in one dashboard.
- Support simulated incident creation and per-person status updates.
- Implement authentication, role-based access control (RBAC), and audit logging.
- Produce technical documentation, tests, and a public demonstration suitable for a software portfolio.

## 5. Target users and permissions

| Role | Intended permissions |
|---|---|
| Administrator | Manage application users, roles, personnel, tags, sites, zones, and checkpoints |
| Safety Officer | View monitoring information, manage simulated incidents, update personnel confirmation records |
| Supervisor | View personnel, access history, tracking history, and reports |
| Viewer | Read-only access to specifically authorized dashboard information |

The backend must enforce the permission matrix; hiding frontend controls alone is insufficient.

## 6. Scope

### 6.1 In scope for version 1.0

| Module | Initial capabilities |
|---|---|
| Personnel Management | Create, view, update, deactivate synthetic personnel; assign identification tags |
| Underground Access Management | Simulate ENTRY/EXIT scans; validate transitions; retain accepted and rejected event history |
| Personnel Tracking | Simulate tag detections at registered checkpoints; show latest detected zone/checkpoint, timestamp, and freshness |
| Emergency Monitoring | Create simulated incidents; snapshot personnel recorded as inside; update per-person confirmation/evacuation status |
| Integrated Dashboard | Display database-derived personnel totals, access state, zone distribution, recent events, active simulated incidents |
| Security & Reporting | Login, backend-enforced RBAC, password hashing, audit logs, basic reports/export |

### 6.2 Out of scope for version 1.0

- Direct integration with Freeport, GBC, Kucing Liar, or any production mine system.
- Real employee identities, credentials, or confidential operational data.
- A verified operational mine map, tunnel coordinates, or actual mine layout.
- Continuous, certified, real-time worker positioning.
- Physical RFID reader deployment, UWB anchors, BLE beacons, or underground wireless hardware.
- Control of ventilation, vehicles, machinery, emergency alarms, or industrial control systems.
- Automated dispatch, evacuation routing, or life-safety decisions.
- Claims of regulatory compliance or safety certification.

Any such capability requires a separately scoped future research or laboratory project.

## 7. Core concepts and business rules

### 7.1 Access state versus tracking state

These are separate concepts:

- **Access state** is derived from validated ENTRY/EXIT events. Initial states: `OUTSIDE` and `INSIDE`.
- **Tracking state** is derived from detection events. It records the latest detected checkpoint/zone and its timestamp.
- **Physical location** is not known merely because a checkpoint event exists. A checkpoint event only records that a tag was detected there at a specific time.

The interface must say **last detected checkpoint** or **last known zone**, never imply that checkpoint data is a confirmed live position.

### 7.2 Access validation

1. Only active personnel with a valid registered tag may create accepted access events.
2. Accept ENTRY only when the derived access state is OUTSIDE.
3. Accept EXIT only when the derived access state is INSIDE.
4. Reject duplicate ENTRY and invalid EXIT transitions.
5. Preserve rejected scan attempts with a rejection reason where appropriate.
6. Use database transactions and consistency controls to prevent concurrent scans from creating contradictory states.
7. Preserve event history; do not silently overwrite prior events.

### 7.3 Tracking validation

1. A tracking event must reference a registered tag/personnel record and a valid checkpoint.
2. Every accepted detection creates a new event record.
3. Derive the latest detection from event time and define a deterministic tie-breaking rule.
4. Display the event timestamp and freshness.
5. A tracking event does not automatically change access state.
6. Mark missing or old detections unknown/stale using a configurable threshold; do not fabricate a position.

### 7.4 Emergency simulation

1. Each incident has a unique ID, type, illustrative location, creation time, status, and creator.
2. At incident creation, snapshot people whose derived access state is INSIDE.
3. Track each person's incident status independently.
4. Initial statuses: `PENDING_CONFIRMATION`, `SAFE_CONFIRMED`, `EVACUATED`, and `UNCONFIRMED`.
5. Record status changes with timestamp and responsible user.
6. An application status is an administrative record; it does not establish a person's actual physical safety.

## 8. Proposed technical architecture

**Pattern:** modular client-server application.

| Layer | Proposed technology / responsibility |
|---|---|
| Web frontend | HTML5, CSS3, vanilla JavaScript |
| Backend API | Python and FastAPI |
| Application logic | Services for personnel, access, tracking, incidents, reporting, audit |
| ORM / data access | SQLAlchemy |
| Database | PostgreSQL |
| Schema migrations | Alembic |
| Event simulator | Python RFID/checkpoint event simulator |
| Network modeling | Cisco Packet Tracer for logical network diagrams/simulation |
| Version control | Git and GitHub |
| Local packaging | Docker / Docker Compose |

These are the approved starting choices. A technology change should be justified in a documented Architecture Decision Record before implementation.

### 8.1 High-level data flow

1. A simulated tag scan identifies a tag and checkpoint.
2. The event processor validates the tag, checkpoint, event type, and business rules.
3. The backend records an accepted or rejected event.
4. PostgreSQL retains event history and related entities.
5. The dashboard requests authorized summaries and event data through the API.
6. Audit records capture relevant user actions.

### 8.2 Stage 0 repository structure

```text
UG-SafeTrack/
├── .github/workflows/ci.yml
├── backend/
│   ├── app/
│   │   ├── db/
│   │   └── main.py
│   ├── migrations/
│   ├── Dockerfile
│   ├── alembic.ini
│   └── requirements.txt
├── docs/
│   ├── ARCHITECTURE.md
│   ├── ERD.md
│   ├── SPEC.md
│   └── UG-SafeTrack_Project_Charter_v1.0.md
├── frontend/
├── network/
├── simulator/
├── tests/
├── .env.example
├── docker-compose.yml
├── pytest.ini
├── requirements-dev.txt
├── .gitignore
└── README.md
```

This is the Stage 0 scaffold. Business routes, business ORM models, database migrations, RFID processing logic, network topologies, and frontend UI are intentionally not implemented yet.

## 9. Initial data model

The entities below are proposed for design review. Exact attributes, nullability, deletion policy, and cardinalities must be finalized in the ERD before database implementation.

| Entity | Responsibility |
|---|---|
| `roles` | Application role definitions |
| `users` | Application accounts |
| `personnel` | Synthetic worker/personnel records |
| `tags` | RFID tag identifiers and assignment state |
| `mine_sites` | Illustrative site context |
| `zones` | Illustrative underground zones |
| `checkpoints` | Detection points associated with zones |
| `access_events` | Append-only ENTRY/EXIT event history |
| `tracking_events` | Append-only checkpoint detection history |
| `incidents` | Simulated incident records |
| `incident_personnel` | Per-person incident snapshot and status |
| `audit_logs` | Trace of important application-user actions |

### 9.1 Relationship outline

- One role can be assigned to multiple users.
- A personnel record can have an assigned tag, with uniqueness and reassignment rules defined explicitly.
- One site contains multiple zones; one zone contains multiple checkpoints.
- One person can generate multiple access events and tracking events.
- One checkpoint can be referenced by multiple tracking events.
- One incident contains multiple incident-personnel records.
- One application user can generate multiple audit records.

## 10. Functional requirements

| ID | Requirement |
|---|---|
| FR-01 | Users can authenticate and log out |
| FR-02 | Backend authorization enforces role permissions |
| FR-03 | Administrators can manage synthetic personnel records |
| FR-04 | Administrators can manage tags, sites, zones, and checkpoints |
| FR-05 | The system validates ENTRY/EXIT state transitions |
| FR-06 | The system records access-event history |
| FR-07 | The system records valid tracking events |
| FR-08 | The system derives and displays the latest detected checkpoint |
| FR-09 | The system marks tracking data freshness/staleness |
| FR-10 | Safety Officers can create simulated incidents |
| FR-11 | The system snapshots personnel recorded as INSIDE when an incident begins |
| FR-12 | Authorized users can update per-person incident status |
| FR-13 | Dashboard summaries are derived from persisted application data |
| FR-14 | Important user actions are written to audit logs |
| FR-15 | Authorized users can view and export basic reports |

## 11. Non-functional requirements

- **Security:** hash passwords with a suitable password-hashing algorithm; enforce RBAC in backend endpoints; validate inputs; protect secrets outside source control.
- **Data integrity:** use primary/foreign keys, uniqueness constraints, transactions, and appropriate indexes.
- **Reliability:** retain event history and provide deterministic derived-state logic.
- **Maintainability:** separate routes, schemas, models, services, and configuration.
- **Usability:** use clear labels, timestamps, status indicators, and responsive layouts.
- **Performance:** define a demo data volume and test API/dashboard responsiveness against it.
- **Privacy:** use synthetic records; never commit real worker data, credentials, tokens, or secrets.
- **Observability:** log errors and important state changes without exposing passwords or secrets.

## 12. Security and privacy baseline

1. Apply least-privilege access and backend-enforced authorization.
2. Store password hashes, never plaintext passwords.
3. Keep secrets in environment variables; provide placeholders only in `.env.example`.
4. Exclude `.env`, virtual environments, caches, and generated artifacts from Git.
5. Validate and normalize external input.
6. Use parameterized database operations through the ORM.
7. Record actor, action, target, timestamp, and result for important audit events.
8. Avoid logging authentication secrets or sensitive personal data.
9. Use synthetic data for screenshots, tests, demos, and public examples.

## 13. User interface pages

1. Login
2. Dashboard
3. Personnel Management
4. Access Monitoring
5. UG Tracking
6. Emergency Center
7. Reports
8. User Management
9. Audit Logs

**Design direction:** modern industrial technology interface, clear information hierarchy, readable tables/status indicators, responsive desktop/tablet layout. A dark or neutral theme with restrained blue accents is a design proposal, not a functional requirement.

## 14. Development roadmap

| Phase | Main work | Exit deliverable |
|---|---|---|
| 01 — Foundation | Charter, problem statement, objectives, scope, assumptions | Approved project baseline |
| 02 — Analysis & Design | Use cases, activity diagrams, architecture, ERD, API contract, wireframes | Reviewed technical design |
| 03 — Backend foundation | FastAPI setup, PostgreSQL, migrations, authentication, RBAC, personnel API | Backend foundation |
| 04 — Access management | Tags, checkpoints, ENTRY/EXIT processing, validation, history | Tested access module |
| 05 — Tracking | RFID simulator, tracking API, zone/checkpoint history, freshness | Tested tracking simulation |
| 06 — Integration | Dashboard, incident simulation, personnel status, reports | Integrated application |
| 07 — QA & security | Unit, integration, business-rule, permission, security tests | Test report and resolved critical defects |
| 08 — Release | Docker setup, documentation, screenshots, demonstration video | Public portfolio release v1.0 |

The initial planning estimate is eight weeks. Actual completion depends on implementation and test results; revise the schedule based on evidence.

## 15. Acceptance criteria for version 1.0

Version 1.0 is acceptable when:

- Authentication works and permissions are enforced by the backend.
- Personnel, tag, site, zone, and checkpoint records can be managed.
- Valid and invalid ENTRY/EXIT transitions follow the defined rules.
- Access history is retained.
- Tracking events are recorded and latest detected checkpoint is shown with timestamp/freshness.
- The UI does not imply checkpoint data is confirmed live positioning.
- An incident captures a consistent personnel snapshot.
- Per-person incident statuses and changes are recorded.
- Dashboard metrics come from the database.
- Important actions generate audit records.
- Automated tests cover principal business rules.
- Setup, configuration, limitations, and demo instructions are documented.

## 16. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Confusion between access state and tracking location | Separate event types, state derivation, and UI labels |
| Stale detections appear current | Show timestamps and configurable stale/unknown indicators |
| Concurrent scans cause inconsistent state | Use transactions, locking/constraints, and concurrency tests |
| Scope grows into a full mine digital twin | Keep physical positioning and hardware out of v1.0 |
| Sensitive data enters the public repository | Use synthetic data, secret scanning, and strict Git ignore rules |
| Prototype is mistaken for operational safety software | Label maps, events, data, and emergency workflows as simulated |

## 17. Initial decisions and open items

### Approved starting decisions

- Project name: UG-SafeTrack.
- Goal: public software portfolio prototype.
- Initial stack: HTML/CSS/vanilla JavaScript, Python/FastAPI, PostgreSQL, SQLAlchemy, Alembic, Docker.
- Initial tracking approach: simulated RFID checkpoint events.
- Mine context: illustrative only; GBC and Kucing Liar are industry-study references.
- Data: synthetic.
- No live Freeport integration or operational mine data.

### To be finalized in Phase 1–2

- Exact project problem framing and measurable demo objectives.
- Illustrative site/zone/checkpoint model.
- Personnel and tag lifecycle rules.
- Stale-event threshold and tie-breaking rule for equal timestamps.
- Incident lifecycle and allowed status transitions.
- Exact API contracts and database attributes.
- Dashboard design and report formats.
- Testing dataset size and performance targets.

Any decision that changes an approved baseline should be recorded, justified, and reflected in affected documents.

## 18. Phase 1 immediate work

Prepare and review the next documents:

1. Problem Statement and Objectives.
2. Scope and System Requirements.
3. Initial Technical Assumptions and Constraints.

Do not begin full application implementation until the foundation and system design have been reviewed.

---

**Document control:** This charter establishes the initial project baseline. Revise it through versioned changes rather than silently contradicting later requirements.
