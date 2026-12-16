# UG-SafeTrack

**Integrated Underground Mine Personnel, Access & Safety Monitoring System**

UG-SafeTrack is an independent portfolio simulation prototype for personnel administration, simulated RFID access events, checkpoint-based tracking, and emergency-incident information workflows in an illustrative underground-mine environment.

> **Simulation notice:** UG-SafeTrack is not an official Freeport system, is not connected to any production mine, and is not a certified safety or emergency-response system. All identities, tags, sites, zones, checkpoints, and events must be synthetic. A checkpoint detection is not proof of a person's current physical location, and an application status is not proof of physical safety.

## Current implementation status

The current implementation branch establishes platform infrastructure only: validated environment configuration, request-scoped SQLAlchemy sessions, process liveness, database readiness, safe error handling, request correlation, structured/redacted logging, a non-root backend image, loopback-only Compose port publication, and automated quality/integration checks.

Business database models/migrations, authentication, RBAC, master-data APIs, access/tracking/incident workflows, simulator, frontend, reporting, and production deployment are not implemented by this foundation milestone. Open Decisions OD-01 through OD-09 remain subject to explicit Project Owner approval.

## Technology baseline

| Area | Technology |
|---|---|
| Frontend | HTML5, CSS3, Vanilla JavaScript (future milestone) |
| Backend | Python 3.12, FastAPI, Uvicorn |
| Database | PostgreSQL 17 |
| ORM / migrations | SQLAlchemy 2.x / Alembic |
| Driver | psycopg 3 |
| Settings | pydantic-settings v2 |
| Quality | pytest, Ruff, mypy |
| HTTP test client | HTTPX ASGITransport |
| Local runtime / CI | Docker Compose / GitHub Actions |

## Local setup

Prerequisites: Git, Python 3.12, Docker Engine/Desktop with Compose v2.

1. Clone the repository and enter it.
2. Copy `.env.example` to `.env` (`Copy-Item .env.example .env` in PowerShell; `cp .env.example .env` on Linux/macOS).
3. Install development dependencies in a virtual environment: `python -m pip install -r requirements-dev.txt`.
4. Start the stack: `docker compose up --build -d`.
5. Verify process liveness at `http://127.0.0.1:8000/health` and database readiness at `http://127.0.0.1:8000/ready`.
6. Run `python -m pytest -q`, `python -m ruff check backend tests`, `python -m ruff format --check backend tests`, and `python -m mypy backend/app`.

The sample credentials are disposable local development values only. Never commit `.env` or production credentials.

## Runtime endpoint meanings

- `GET /health` returns `{"status":"ok"}` without querying PostgreSQL.
- `GET /ready` executes a read-only `SELECT 1`. It returns HTTP 503 if the database cannot be reached.
- Both endpoints return a correlation ID in `X-Request-ID`.

## Foundation CI evidence

The implementation branch passed GitHub Actions [run #30](https://github.com/its-reinold/UG-SafeTrack/actions/runs/49710766888) on commit `ffe77c86add0ca293ba058537ebc0ab12aa7293b`:

- Ruff format check: PASS.
- Ruff lint: PASS.
- Strict mypy: PASS.
- PostgreSQL 17.12 integration test job: **11 passed in 0.50s**.
- Docker Compose configuration, non-root backend image build, clean stack startup, `/health` and PostgreSQL-backed `/ready` HTTP 200 responses, and stack cleanup: PASS.

This validates the foundation scope only. It does not validate future business workflows, authentication/RBAC, business migrations, or production deployment. A Docker Compose run on the developer's own workstation is still NOT RUN; the Compose evidence above is from GitHub Actions.

## Development and safety boundaries

- Follow `docs/DEVELOPMENT_WORKFLOW.md` and `docs/IMPLEMENTATION_ROADMAP.md`.
- Preserve the five-layer logical model and modular-monolith implementation direction.
- Use synthetic data only; no production mine layouts, company data, RFID hardware, or operational networks.
- Keep access state separate from last-detected checkpoint.
- Keep domain rules in services/domain code, not HTTP routes or frontend JavaScript.
- Do not create business schema or encode unresolved OD-01..OD-09 decisions without Project Owner approval.
- A passing foundation test suite does not imply business functionality or production readiness.

See `docs/PLATFORM_FOUNDATION.md` for the infrastructure contracts and scope of this milestone.
