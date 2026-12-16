# Runtime Readiness Foundation

**Milestone:** Platform Readiness Foundation  
**Status:** Implemented; PostgreSQL-backed CI PASS on implementation commit `a338f6ffd411400dbf57cb6f419693baf2681e5d` (GitHub Actions run #4, 3 passed). The latest test-typing follow-up commit `6073afb6f62821d139807a6490a60a957732c8a7` was re-run locally (3 passed). Docker Compose workstation smoke test: NOT RUN.  
**Scope:** Runtime probes and database connectivity only. No business models, migrations, or business endpoints are introduced.

## 1. Health and readiness contracts

| Endpoint | Meaning | Database dependency | Success response |
|---|---|---|---|
| `GET /health` | Process liveness | No | `200 {"status":"ok"}` |
| `GET /ready` | Application readiness | Yes; executes `SELECT 1` | `200 {"status":"ready","dependencies":{"database":"ok"}}` |

If the database connection or probe fails with a SQLAlchemy database error, `GET /ready` returns HTTP 503 with the stable error code `DATABASE_UNAVAILABLE`. Internal driver/connection details are not returned to the caller.

The readiness check is read-only. It does not require a business table, perform a migration, or alter application data.

## 2. Container behavior

- PostgreSQL 17 retains its `pg_isready` health check.
- The backend waits for the PostgreSQL container to become healthy before startup.
- The backend container health check now calls `/ready`, proving that the application can query the configured database rather than merely proving that the FastAPI process responds.
- PostgreSQL's host port is bound to loopback only (`127.0.0.1`). Set `POSTGRES_PORT` to avoid a local port conflict.

## 3. Automated verification

GitHub Actions run #4 for PR #2 started a disposable PostgreSQL 17 service container (PostgreSQL 17.12), waited until its health check reported healthy, installed the project requirements under Python 3.12, and ran the API suite:

- Workflow run: https://github.com/its-reinold/UG-SafeTrack/actions/runs/49704975692
- Tested implementation commit: `a338f6ffd411400dbf57cb6f419693baf2681e5d`
- Result: `3 passed in 0.50s`
- Job conclusion: success

The current branch includes a follow-up type-annotation-only test commit (`6073afb6f62821d139807a6490a60a957732c8a7`). Its current test files were re-run locally and returned `3 passed` using an ephemeral SQLite URL because this execution environment does not provide a local Docker daemon or PostgreSQL service. The local run is not represented as PostgreSQL integration evidence; the PostgreSQL evidence is the GitHub Actions run above.

The API tests use HTTPX `ASGITransport` instead of Starlette `TestClient`, avoiding the deprecated TestClient/httpx integration that emitted a warning in the prior CI run.

Coverage in this milestone:

- Liveness remains available independently of database connectivity.
- Readiness returns success after a real PostgreSQL query in CI.
- Readiness maps database failures to HTTP 503.
- Readiness does not expose synthetic database exception details.

## 4. Local test procedure

1. Copy `.env.example` to `.env`.
2. Start PostgreSQL: `docker compose up -d db`.
3. Install development dependencies: `python -m pip install -r requirements-dev.txt`.
4. Point the host-side test process at the loopback-published PostgreSQL port.

Windows PowerShell:

```powershell
$env:DATABASE_URL = "postgresql+psycopg://ug_safetrack:local_dev_only_not_for_production@127.0.0.1:5432/ug_safetrack"
python -m pytest -q
Remove-Item Env:DATABASE_URL
```

Linux/macOS:

```bash
DATABASE_URL='postgresql+psycopg://ug_safetrack:local_dev_only_not_for_production@127.0.0.1:5432/ug_safetrack' python -m pytest -q
```

To run the full application, use `docker compose up --build -d`, then check both `/health` and `/ready`.

## 5. Explicit exclusions and blocked work

This milestone does not resolve OD-01 through OD-09. It does not create the 12-table business schema, an Alembic revision, authentication, RBAC, personnel/access/tracking/incident services, frontend screens, or simulator behavior.

Docker Compose runtime execution on a developer workstation remains unverified until the local smoke test above is performed. The PostgreSQL-backed CI run is evidence only for the readiness API tests and does not prove full Docker Compose orchestration or future business functionality.
