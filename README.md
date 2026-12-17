# UG-SafeTrack

**Integrated Underground Mine Personnel, Access & Safety Monitoring System**

UG-SafeTrack is an educational portfolio prototype intended to model underground-mine personnel, access, tracking, and incident-information concepts using synthetic data. The current canonical Stage 0 branch provides the backend platform foundation only. The domain workflows described in the specification are not implemented yet.

> **Safety and simulation notice:** UG-SafeTrack is not an official Freeport system, is not connected to a production mine, and is not a certified mining-safety, personnel-accountability, or emergency-response system. All identities, tags, sites, zones, checkpoints, and events must be synthetic. A checkpoint detection is not proof of a person's current physical location, and an application status is not proof of physical safety.

## Current project status

The canonical Stage 0 review base is `chore/stage-0-governance-and-docs` at `06d5e8b6fe319e66ce57d22e5b67dc7c8a3f93bc`. This is a development foundation and has not been merged into `main`.

The latest Stage 0 Wave 2 integration candidate is **PR #19** on `integration/stage0-wave2`, head `1b17d5173879f0adb34ebde404c04ee044847bf6`. PR #19 is **OPEN / DRAFT / NOT MERGED**. It is the current integration/evidence candidate, not the canonical branch, not accepted, and not a production release. `main` remains at `70d4623d64d6d7ee84b2776f351fd92897732547`.

### Implemented Stage 0 platform foundation

The canonical review base provides the platform foundation only:

- **FastAPI application:** minimal backend service with process liveness and database readiness endpoints.
- **Validated configuration:** Pydantic Settings validates `APP_ENV`, `LOG_LEVEL`, and `DATABASE_URL`; the database URL is represented as `SecretStr`.
- **Database infrastructure:** SQLAlchemy session lifecycle, PostgreSQL connectivity foundation, and Alembic scaffolding. No business tables or business migrations are created.
- **Health probes:** `GET /health` checks process liveness; `GET /ready` executes a read-only database query and reports HTTP 503 when the database is unavailable.
- **Platform security foundation:** request correlation, an error-response envelope, structured JSON logging, a non-root backend container, and loopback-only Compose port publication.
- **Automated platform checks:** Ruff, mypy, PostgreSQL-backed pytest, and Docker Compose startup/health smoke coverage.

### Additional hardening in PR #19 — candidate only

The OPEN/DRAFT PR #19 candidate consolidates expanded logging redaction, request-correlation/error regression coverage, Gitleaks, pip-audit, and Bandit security CI. Platform Foundation CI and Security CI both passed on the exact PR #19 head `1b17d5173879f0adb34ebde404c04ee044847bf6` (runs [#49967207606](https://github.com/its-reinold/UG-SafeTrack/actions/runs/49967207606) and [#49967207623](https://github.com/its-reinold/UG-SafeTrack/actions/runs/49967207623)). These are developer CI results, not independent QA acceptance or security certification. The candidate has not been merged into the canonical review base.

### Pending independent QA

Independent GPT-02 verification of the exact PR #19 integration SHA remains **PENDING / NOT ACCEPTED**. Project Owner workstation Docker Compose execution and Project Owner acceptance also remain **NOT VERIFIED**. Green developer CI does not substitute for those gates.

### Proposed design — not approved

The logical ERD, specifications, ADR-0001 through ADR-0009, and OD-01 through OD-09 contain design proposals. All nine ADRs remain **PROPOSED** and all nine Open Decisions remain **OPEN / UNRESOLVED** pending explicit Project Owner decisions. A recommendation or the presence of a document is not approval.

### Business implementation — blocked / not implemented

The following capabilities are not available in the Stage 0 platform foundation and are not authorized by unresolved design proposals:

- Business database models, business tables, and Alembic business migrations.
- User authentication, login/logout, password lifecycle, and RBAC enforcement.
- Personnel, tag, site, zone, checkpoint, or user-management business APIs.
- ENTRY/EXIT processing or access-state transitions.
- RFID tracking-event ingestion, latest-detection logic, or location-freshness processing.
- Incident creation, personnel snapshots, confirmation/evacuation workflows, or incident reporting.
- Frontend screens, dashboards, simulator behavior, and production mine-system integrations.

The logical entities and domain rules in `docs/ERD.md` and `docs/SPEC.md` are proposals/specifications only. Documentation does not mean the corresponding schema or behavior exists.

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

- **Canonical review base:** `06d5e8b6fe319e66ce57d22e5b67dc7c8a3f93bc` passed GitHub Actions run [#49713607628](https://github.com/its-reinold/UG-SafeTrack/actions/runs/49713607628) on 16 December 2026. This is historical evidence for the canonical base SHA.
- **Latest integration candidate:** PR #19 head `1b17d5173879f0adb34ebde404c04ee044847bf6` passed Platform Foundation CI run [#49967207606](https://github.com/its-reinold/UG-SafeTrack/actions/runs/49967207606) and Security CI run [#49967207623](https://github.com/its-reinold/UG-SafeTrack/actions/runs/49967207623) on 17 December 2026. Platform CI reported 34 passing PostgreSQL-backed tests and successful Compose health checks. Security CI reported successful Gitleaks, pip-audit, and Bandit jobs.
- These runs apply to the exact PR #19 integration head. They do not validate subsequent documentation commits or establish independent QA acceptance.
- Docker execution on the Project Owner's own workstation remains **NOT VERIFIED**.
- Independent GPT-02 QA and Project Owner acceptance remain **PENDING**.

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
