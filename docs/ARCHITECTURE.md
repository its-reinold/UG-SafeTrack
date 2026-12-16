# UG-SafeTrack — Logical Architecture (Stage 0)

## Approved five-layer model

| Layer | Name | Responsibility | Stage 0 status |
|---|---|---|---|
| L1 | Frontend Web Application | Browser-based client using HTML, CSS, and vanilla JavaScript | Folder/documentation placeholder only; no UI |
| L2 | REST API and Backend Services | FastAPI service boundary and HTTP endpoints | FastAPI infrastructure probes `GET /health` and `GET /ready`; no business endpoints |
| L3 | Business Logic and Event Processing | Future validation and processing of access, tracking, and incident events | Not implemented |
| L4 | Database and Persistent Storage | PostgreSQL with SQLAlchemy and Alembic foundations | PostgreSQL service and ORM/migration scaffolding; no business schema |
| L5 | RFID and Checkpoint Simulation | Python event source for simulated tag detections | Folder placeholder only; no simulator |

These are logical system components, not a claim that each item is a separate physical network layer. The simulator is an event source that will submit synthetic events through the API. The API will validate and process those events before persistent storage. The frontend will read authorized data through the API.

## Logical interaction

```mermaid
flowchart LR
    SIM["L5 — Python RFID / checkpoint simulator"] -->|synthetic scan event| API["L2 — FastAPI REST API"]
    UI["L1 — Vanilla JS web client"] <-->|HTTP requests / responses| API
    API --> BL["L3 — Business logic and event processing"]
    BL <-->|SQLAlchemy| DB[("L4 — PostgreSQL")]
    DB --> MIG["Alembic schema migration tooling"]
```

## Runtime baseline

- Docker Compose starts PostgreSQL and the FastAPI backend.
- PostgreSQL has a `pg_isready` health check.
- Backend waits for the database container health check before startup.
- `GET /health` is the process-liveness endpoint. It returns `200 {"status":"ok"}` when the FastAPI process responds and has **no database dependency**.
- `GET /ready` is the database-backed readiness endpoint. It obtains the configured SQLAlchemy session and executes the read-only `SELECT 1` query. A successful query returns `200 {"status":"ready","dependencies":{"database":"ok"}}`.
- If the readiness query raises a SQLAlchemy database error, the endpoint returns HTTP `503` with the safe `DATABASE_UNAVAILABLE` error code and a generic message. Driver details, SQL, connection URLs, and credentials are not exposed in the response.
- Docker Compose uses `GET /ready` for the backend container health check and starts the backend only after the PostgreSQL service health check succeeds. This does not change the independent liveness meaning of `GET /health`.
- These probes are infrastructure checks only; they do not indicate that future business workflows are available.

## Stage 0 exclusions

No business API routes, ORM business models, database migrations, frontend UI, RFID simulator logic, Packet Tracer topology, or actual mine layout are implemented in this stage.
