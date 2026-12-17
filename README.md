# UG-SafeTrack

**Integrated Underground Mine Personnel, Access & Safety Monitoring System**

UG-SafeTrack is an educational portfolio prototype intended to model underground-mine personnel, access, tracking, and incident-information concepts using synthetic data. The current canonical Stage 0 branch provides the backend platform foundation only. The domain workflows described in the specification are not implemented yet.

> **Safety and simulation notice:** UG-SafeTrack is not an official Freeport system, is not connected to a production mine, and is not a certified mining-safety, personnel-accountability, or emergency-response system. All identities, tags, sites, zones, checkpoints, and events must be synthetic. A checkpoint detection is not proof of a person's current physical location, and an application status is not proof of physical safety.

## Current project status

The canonical Stage 0 integration branch is `chore/stage-0-governance-and-docs`. It is a development foundation, not a production release. At the time of this report, that branch has not been merged into `main`.

### Implemented platform foundation

The canonical branch currently contains:

- **FastAPI application:** a minimal backend service with process liveness and database readiness endpoints.
- **Validated configuration:** Pydantic Settings validates `APP_ENV`, `LOG_LEVEL`, and `DATABASE_URL`; the database URL is represented as `SecretStr` and restricted to supported PostgreSQL/psycopg or SQLite test URLs.
- **Database infrastructure:** SQLAlchemy session lifecycle and PostgreSQL connectivity foundation, with Alembic scaffolding. No business tables or business migrations are created.
- **Health probes:** `GET /health` checks process liveness without depending on PostgreSQL; `GET /ready` executes a read-only database query and reports HTTP 503 when the database is unavailable.
- **Request context and errors:** request correlation middleware and a consistent error-response envelope are included in the platform foundation.
- **Logging and request correlation:** structured JSON logging, recursive redaction of sensitive fields and nested values, redaction of credential text/authorization values/database URLs/DSNs, validated request IDs, and safe HTTP error responses are implemented in the Stage 0 integration branch. Additional regression coverage is included in Draft PR #19; independent GPT-02 verification and Project Owner acceptance remain pending. This is not a security certification.
- **Container baseline:** the backend Docker image runs as the non-root `app` user. Docker Compose publishes the backend and PostgreSQL ports on host loopback (`127.0.0.1`).
- **Automated checks:** the GitHub Actions workflow runs Ruff formatting/lint checks, mypy, PostgreSQL-backed pytest tests, and a Docker Compose build/startup/health smoke test.

### Not implemented

The following capabilities are not available in this Stage 0 foundation:

- User authentication, login/logout, password lifecycle, and RBAC enforcement.
- Personnel, tag, site, zone, checkpoint, or user-management business APIs.
- ENTRY/EXIT processing or access-state transitions.
- RFID event generation, underground positioning, live workforce tracking, or location freshness processing.
- Incident creation, personnel snapshots, confirmation/evacuation workflows, and incident reporting.
- Frontend application screens, dashboards, or reporting.
- Production mine-system integrations, hardware integrations, deployment, or operational monitoring.

The logical entities and domain rules are documented in `docs/ERD.md` and `docs/SPEC.md`; documentation does not mean that the corresponding database schema or business behavior exists.

## Technology baseline

| Area | Current foundation |
|---|---|
| Runtime | Python 3.12 |
| API | FastAPI and Uvicorn |
| Configuration | Pydantic Settings |
| Database | PostgreSQL 17 |
| ORM and migration tooling | SQLAlchemy 2.x and Alembic |
| PostgreSQL driver | psycopg 3 |
| Test runner | pytest |
| HTTP test transport | HTTPX ASGITransport |
| Quality checks | Ruff and mypy |
| Container runtime | Docker Engine/Desktop and Docker Compose v2 |
| CI | GitHub Actions |

The test helper uses HTTPX `ASGITransport` directly rather than Starlette's `TestClient`. This avoids the deprecated TestClient/httpx integration path observed on the original main baseline. Do not add `httpx2` without a separate compatibility reason and test evidence.

## Local development

### Prerequisites

Install Git, Python 3.12, Docker Engine or Docker Desktop, and Docker Compose v2.

### 1. Clone and select the canonical Stage 0 branch

```bash
git clone https://github.com/its-reinold/UG-SafeTrack.git
cd UG-SafeTrack
git switch --track origin/chore/stage-0-governance-and-docs
```

The canonical branch is under review. The default `main` branch remains on the earlier baseline until the Project Owner's release/integration process approves a change.

### 2. Configure local environment

Copy `.env.example` to `.env`.

PowerShell:

```powershell
Copy-Item .env.example .env
```

Linux/macOS:

```bash
cp .env.example .env
```

The values in `.env.example` are disposable local-development values only. Never commit `.env`, reuse the sample password outside local development, or place production credentials in the repository.

### 3. Install development dependencies

Create and activate a virtual environment, then install the declared development requirements.

Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

Linux/macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
```

### 4. Start the Compose stack

```bash
docker compose config
docker compose up --build -d
docker compose ps
```

### 5. Check application health

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/ready
```

Expected responses when the stack is healthy:

```json
{"status":"ok"}
```

```json
{"status":"ready","dependencies":{"database":"ok"}}
```

`/health` confirms that the API process responds. `/ready` confirms that the configured database can execute a query. Do not treat these endpoints as evidence that any mining-safety business workflow is operational.

### 6. Run tests and quality checks

```bash
python -m pytest -q
python -m ruff format --check backend tests scripts
python -m ruff check backend tests scripts
python -m mypy backend/app
```

Stop the local stack when finished:

```bash
docker compose down
```

Use `docker compose down --volumes` only when you intentionally want to delete the local PostgreSQL data volume.

## Verification evidence and limitations

The canonical base commit `06d5e8b6fe319e66ce57d22e5b67dc7c8a3f93bc` passed GitHub Actions run [#49713607628](https://github.com/its-reinold/UG-SafeTrack/actions/runs/49713607628) on 16 December 2026. The run completed both the backend-quality/PostgreSQL test job and the Docker Compose smoke-test job successfully; the pytest log reported **11 passed**. This is evidence for the canonical base commit, not a substitute for the checks on any later reconciliation commit.

Docker execution on the Project Owner's own workstation remains **NOT VERIFIED**. GitHub-hosted CI success must not be presented as a local workstation test.

## Project documentation and governance

- `docs/SPEC.md` — Stage 0 specification and domain-rule definitions.
- `docs/ERD.md` — logical data model; no physical business tables are created in this foundation.
- `docs/ARCHITECTURE.md` — five-layer logical architecture.
- `docs/PLATFORM_FOUNDATION.md` — platform infrastructure contracts and boundaries.
- `docs/DEVELOPMENT_WORKFLOW.md` — implementation and review workflow.
- `docs/IMPLEMENTATION_ROADMAP.md` — staged implementation roadmap.
- `docs/adr/README.md` — architecture decision register.

ADR-0001 through ADR-0009 and their related Open Decisions remain **PROPOSED** pending explicit Project Owner decisions. Do not create business migrations or implement business workflows based on unresolved decisions.

---

UG-SafeTrack is an educational software prototype using synthetic data. It is not a certified safety system, a source of truth for actual worker whereabouts, or a substitute for mine procedures, communication systems, emergency response, or competent site personnel.
