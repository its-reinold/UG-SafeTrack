# UG-SafeTrack — Logical ERD (Stage 0)

**Status:** Logical proposal based on the approved 12-table list and A01–A07, T01–T06, E01–E05.  
**Important:** This is a logical model, not a migration or finalized physical schema. The DC-02 accepted/rejected checkpoint rule below is documented as a proposal only. Column types, exact nullability, tag lifecycle, tie-break policy, incident lifecycle, and retention rules remain subject to approval before database implementation.

## 1. Mermaid ER diagram

```mermaid
erDiagram
    ROLES ||--o{ USERS : assigns

    PERSONNEL o|--o{ TAGS : "optional assignment / cardinality TBD"

    MINE_SITES ||--o{ ZONES : contains
    ZONES ||--o{ CHECKPOINTS : contains

    PERSONNEL ||--o{ ACCESS_EVENTS : generates
    TAGS ||--o{ ACCESS_EVENTS : identifies
    CHECKPOINTS ||--o{ ACCESS_EVENTS : records_at

    PERSONNEL ||--o{ TRACKING_EVENTS : generates
    TAGS ||--o{ TRACKING_EVENTS : identifies
    CHECKPOINTS ||--o{ TRACKING_EVENTS : detects_at

    USERS ||--o{ INCIDENTS : creates
    ZONES ||--o{ INCIDENTS : "illustrative location (proposed)"
    INCIDENTS ||--o{ INCIDENT_PERSONNEL : snapshots
    PERSONNEL ||--o{ INCIDENT_PERSONNEL : included_in
    USERS ||--o{ INCIDENT_PERSONNEL : updates_status

    USERS ||--o{ AUDIT_LOGS : performs

    ROLES {
        uuid role_id PK
        string role_name UK
    }
    USERS {
        uuid user_id PK
        uuid role_id FK
        string username UK
        string password_hash
        string account_status
    }
    PERSONNEL {
        uuid personnel_id PK
        string personnel_code UK
        string display_name
        string department
        string personnel_status
    }
    TAGS {
        uuid tag_id PK
        uuid personnel_id FK
        string tag_uid UK
        string assignment_status
    }
    MINE_SITES {
        uuid site_id PK
        string site_code UK
        string site_name
    }
    ZONES {
        uuid zone_id PK
        uuid site_id FK
        string zone_code
        string zone_name
    }
    CHECKPOINTS {
        uuid checkpoint_id PK
        uuid zone_id FK
        string checkpoint_code
        string checkpoint_name
        string checkpoint_status
    }
    ACCESS_EVENTS {
        uuid access_event_id PK
        uuid personnel_id FK "nullable for unresolved rejected scan"
        uuid tag_id FK "nullable for unknown tag"
        uuid checkpoint_id FK "nullable for unresolved checkpoint"
        string submitted_tag_uid
        string submitted_checkpoint_code
        string event_type
        string event_result
        string rejection_reason
        datetime event_at
    }
    TRACKING_EVENTS {
        uuid tracking_event_id PK
        uuid personnel_id FK
        uuid tag_id FK
        uuid checkpoint_id FK
        datetime detected_at
    }
    INCIDENTS {
        uuid incident_id PK
        uuid creator_user_id FK
        uuid location_zone_id FK
        string incident_type
        string incident_status
        datetime created_at
    }
    INCIDENT_PERSONNEL {
        uuid incident_personnel_id PK
        uuid incident_id FK
        uuid personnel_id FK
        string personnel_incident_status
        datetime status_updated_at
        uuid updated_by_user_id FK
    }
    AUDIT_LOGS {
        uuid audit_log_id PK
        uuid actor_user_id FK
        string action
        string target_type
        string target_id
        json details_json
        datetime occurred_at
    }
```

## 2. Table responsibilities and proposed relationships

| Table | Purpose | Key relationships |
|---|---|---|
| `roles` | Application role definitions | One role may be referenced by many `users` |
| `users` | Application accounts and password hashes | Each user references one role; users may create incidents and audit records |
| `personnel` | Synthetic worker/personnel identity | Referenced by tags, access events, tracking events, and incident snapshots |
| `tags` | Synthetic RFID identifiers and assignment state | Assigned to personnel according to a lifecycle policy that remains open; tag UID must be unique |
| `mine_sites` | Illustrative underground site context | One site contains multiple zones |
| `zones` | Illustrative logical underground areas | Each zone belongs to one site; a zone contains checkpoints; incident location may reference a zone |
| `checkpoints` | Detection/access points | Each checkpoint belongs to one zone and may be referenced by access and tracking events |
| `access_events` | Accepted and rejected ENTRY/EXIT attempts | Resolved FKs reference personnel, tag, and checkpoint. Resolved FKs may be null for rejected attempts that cannot be resolved; submitted synthetic identifiers are retained separately. |
| `tracking_events` | Append-only synthetic tag-detection history | References personnel, tag, and detecting checkpoint |
| `incidents` | Simulated incident metadata | Created by a user; proposed location reference to a zone |
| `incident_personnel` | Personnel snapshot and per-person incident status | Join entity between incidents and personnel; updated by a user |
| `audit_logs` | Important application-user activity trace | References the acting user; `details_json` stores structured change details such as previous/new incident-personnel status for E04. |

## 3. Primary-key and foreign-key constraints

The following are logical constraints required or directly implied by the model. They must be translated into SQL constraints during a later approved migration.

| Table | Primary key | Foreign keys | Candidate uniqueness / validation constraints |
|---|---|---|---|
| `roles` | `role_id` | — | `role_name` unique; accepted role names include the four approved roles |
| `users` | `user_id` | `role_id -> roles.role_id` | `username` unique; `password_hash` required; never store plaintext password |
| `personnel` | `personnel_id` | — | `personnel_code` unique; status domain must distinguish active/inactive |
| `tags` | `tag_id` | `personnel_id -> personnel.personnel_id` | `tag_uid` unique; assignment cardinality and historical reassignment policy are open (OD-01) |
| `mine_sites` | `site_id` | — | `site_code` unique |
| `zones` | `zone_id` | `site_id -> mine_sites.site_id` | `(site_id, zone_code)` unique |
| `checkpoints` | `checkpoint_id` | `zone_id -> zones.zone_id` | `(zone_id, checkpoint_code)` unique |
| `access_events` | `access_event_id` | nullable personnel, tag, checkpoint FKs for rejected/unresolved scans | `event_type` limited to ENTRY/EXIT; `event_result` limited to ACCEPTED/REJECTED; rejected rows require a reason and retain submitted tag/checkpoint identifiers; accepted rows require resolved personnel, tag, and checkpoint FKs; event row is immutable after recording except a governed correction process |
| `tracking_events` | `tracking_event_id` | personnel, tag, checkpoint FKs | Accepted detections only; recorded timestamp required; do not update prior detection to replace it |
| `incidents` | `incident_id` | creator user and proposed location zone FKs | incident ID unique; incident type/status required; lifecycle values/transitions remain open (OD-04) |
| `incident_personnel` | `incident_personnel_id` | incident, personnel, updater user FKs | `(incident_id, personnel_id)` unique to prevent duplicate snapshot rows; status limited to approved per-person values; every status update also appends an audit record with previous/new values, actor, and time |
| `audit_logs` | `audit_log_id` | actor user FK | action and occurrence timestamp required; `details_json` stores structured change details; retention and nullable/system actor policy remain open (OD-07) |

## 4. Referential and business-consistency constraints

1. An accepted access event must reference a registered tag consistently assigned to the referenced active personnel at scan time (A01). A rejected attempt may not resolve to a registered tag/personnel, so its resolved `tag_id` and `personnel_id` FKs must be nullable; retain submitted synthetic identifiers (for example `submitted_tag_uid`) and the rejection reason to satisfy A06. The simple foreign keys shown above do not alone guarantee cross-record consistency; enforce it in the backend transaction and consider a composite FK after tag lifecycle is finalized.
2. Checkpoint resolution depends on the event result (DC-02):
   - An ACCEPTED access event MUST reference a registered checkpoint; `checkpoint_id` must resolve to that registered checkpoint.
   - A REJECTED event may have `checkpoint_id = NULL` when the submitted checkpoint code cannot be resolved.
   - Preserve the originally submitted checkpoint code in `submitted_checkpoint_code`, even when no registered checkpoint record can be resolved. Retain the rejection reason.
   - This is a proposed/documented rule only. It does not authorize or create business ORM models, SQL migrations, database constraints, endpoints, or application logic.
3. A tracking event's `personnel_id`, `tag_id`, and `checkpoint_id` must identify a consistent registered association (T01).
4. Access state is derived from the latest accepted access event for a person. Rejected access events never change the derived state (A02–A06).
5. Processing the access-state check and inserting an accepted event must be atomic and serialized per person (A07). A PostgreSQL row lock on the personnel row is a candidate implementation.
6. Tracking detections append new rows. They do not update access state (T02/T05).
7. Latest tracking event ordering requires a deterministic tie-break when timestamps are equal. The tie-break is not selected in Stage 0 (OD-02); until approved, equal-time results must be treated as ambiguous.
8. Tracking freshness requires a configured threshold. No duration is chosen in Stage 0 (OD-03).
9. Incident creation must capture a consistent snapshot of personnel derived as `INSIDE` at the incident-creation point in time (E02). The transaction/isolation strategy must be tested during implementation.
10. `(incident_id, personnel_id)` must be unique in `incident_personnel`. Each status update must retain actor and timestamp and append an `audit_logs` record whose structured `details_json` contains at least the previous and new status (E03/E04).
11. The proposed `incidents.location_zone_id` is an illustrative location reference only. Confirm whether zone is the required incident-location granularity before migration (OD-05).

## 5. Decisions intentionally not finalized

| ID | Open decision | Current handling |
|---|---|---|
| OD-01 | Tag assignment cardinality and reassignment history | `tags.personnel_id` is shown as a provisional association; decide one-current-tag vs historical assignments before constraints/migration |
| OD-02 | T03 timestamp tie-break | Do not choose a winning checkpoint when timestamps tie until a deterministic policy is approved |
| OD-03 | T04/T06 stale threshold | Keep threshold configurable and unset in Stage 0 |
| OD-04 | Incident lifecycle | Incident status column is present, but allowed values/transitions are not defined yet |
| OD-05 | Incident location representation | Zone FK is provisional; confirm required location model |
| OD-06 | Timestamp policy | UTC storage is proposed; confirm ingestion, display, and ordering policy before implementation |
| OD-07 | Audit actor/retention | Define retention period and whether system-generated events may omit an actor before migration |
| OD-08 | Idempotency, replay protection, and canonical event ordering | Define duplicate/replay handling and stable event-ingestion ordering before access/tracking ingestion contracts are implemented |
| OD-09 | Incident snapshot point and isolation semantics | Define the snapshot's logical time boundary and the PostgreSQL transaction/isolation strategy before incident snapshot implementation |

## 6. Stage 0 database status

No SQLAlchemy business model, database table, or Alembic migration is created in Stage 0. The Compose PostgreSQL service is infrastructure scaffolding only. The ERD must be reviewed and the open decisions above resolved before the first schema migration.
