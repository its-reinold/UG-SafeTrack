# Platform Foundation — Runtime and Backend Infrastructure

**Milestone:** 00.1 — Platform foundation and runtime hardening  
**Scope:** Application infrastructure only; no business ORM models, business tables, migrations, authentication routes, RBAC policy, or domain workflows.

## Runtime contracts

| Endpoint | Contract | Database dependency |
|---|---|---|
| `GET /health` | `200 {"status":"ok"}`; process liveness only | None |
| `GET /ready` | `200 {"status":"ready","dependencies":{"database":"ok"}}` after `SELECT 1` | Required |

A database failure returns HTTP 503 with a stable `DATABASE_UNAVAILABLE` code. Driver messages, SQL, connection URLs, and credentials are not returned to clients. The backend container health check uses `/ready`; `/health` remains independent of PostgreSQL.

## Configuration and sessions

- `Settings` validates `APP_ENV`, `LOG_LEVEL`, and `DATABASE_URL` from environment variables or a local `.env` file.
- `DATABASE_URL` is represented as `SecretStr` and is accepted only for PostgreSQL/psycopg or SQLite test runs.
- The engine is created lazily with respect to network connectivity and uses `pool_pre_ping`.
- `get_db()` yields one synchronous SQLAlchemy `Session` per request and always closes it. It never commits implicitly; future services own explicit transaction boundaries.
- Alembic obtains its URL from the same validated settings instead of an INI-file credential fallback. Metadata remains intentionally empty until approved business models exist.

## Request and error handling

- A pure ASGI middleware validates or generates `X-Request-ID`, stores it in request state/context, and returns it in the response header.
- Error responses use a stable envelope with an error code, safe message, and request ID.
- Validation errors expose field locations and error types only; submitted values are not echoed.
- Unexpected exceptions return a generic 500 response. Logs contain exception type and request context, not exception text or stack traces.

## Logging and secret handling

Application logs are JSON. Common credential fields and credential-like message fragments are redacted. Request logs include method, path, status, duration, and correlation ID only; query strings and request bodies are not logged.

## Container/network boundary

- The backend image runs as a dedicated non-root `app` user.
- Compose-published backend and PostgreSQL ports bind to host loopback only.
- Uvicorn listens on `0.0.0.0` inside the container network namespace; that does not expose the published service on all host interfaces.
- `.dockerignore` excludes local environment files, virtual environments, caches, and Git metadata.
- The Compose backend health check waits on database readiness.

## Validation evidence

GitHub Actions [run #30](https://github.com/its-reinold/UG-SafeTrack/actions/runs/49710766888) validated commit `ffe77c86add0ca293ba058537ebc0ab12aa7293b` and completed successfully:

- Ruff formatting check: PASS.
- Ruff lint: PASS.
- Strict mypy for `backend/app`: PASS.
- PostgreSQL 17.12 integration suite: **11 passed in 0.50s**.
- Compose configuration validation: PASS.
- Non-root backend image build and clean Compose startup: PASS.
- Live `GET /health` and PostgreSQL-backed `GET /ready` probes returned their expected HTTP 200 payloads: PASS.
- Compose cleanup and volume removal: PASS.

The developer-workstation Compose smoke test is NOT RUN because Docker is unavailable in the implementation execution environment. CI validates the Compose runtime on a GitHub-hosted runner; it does not establish that the stack was run on the Project Owner's workstation.

These results apply only to the platform foundation. They do not imply business schema, authentication, RBAC, access/tracking/incident workflows, simulator, frontend, or production readiness.

## Explicit exclusions and approval gates

No decisions OD-01 through OD-09 are accepted here. This milestone does not decide tag assignment cardinality, tracking tie-break/freshness, incident lifecycle/location, timestamp policy, audit retention/system actor, idempotency/replay contracts, or incident snapshot isolation. The 12 logical business entities are not materialized into ORM models or migrations in this milestone.
