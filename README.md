# UG-SafeTrack

**Integrated Underground Mine Personnel, Access & Safety Monitoring System**

UG-SafeTrack is an independent software portfolio prototype for demonstrating personnel administration, simulated RFID access events, checkpoint-based tracking events, and emergency-incident information workflows in an illustrative underground-mine environment.

> **Simulation notice:** UG-SafeTrack is not an official Freeport system, is not connected to any production mine, and is not a certified safety or emergency-response system. All identities, tags, sites, zones, checkpoints, and events used by the application must be synthetic. A checkpoint detection is not proof of a person's current physical location, and an application status is not proof of physical safety.

## Project status

**Current repository stage: Stage 0 — Foundation**

The `main` branch baseline is intentionally limited to project documentation, a FastAPI application skeleton with process-liveness `GET /health`, a PostgreSQL/Docker Compose foundation, SQLAlchemy/Alembic scaffolding, one health-endpoint test, and a GitHub Actions test workflow.

A separate Draft PR #2 (`feat/platform-readiness`) proposes a database-backed `GET /ready` endpoint, PostgreSQL-backed CI, and three API tests. Its PostgreSQL 17.12 CI run passed, but the PR is not merged; do not treat those changes as part of `main` yet.

The following capabilities are **planned and not yet implemented**: authentication, backend-enforced RBAC, business database tables and migrations, personnel/tag/site/zone/checkpoint management, access processing, tracking processing, incident workflows, audit services, simulator logic, frontend dashboard, reporting, and Packet Tracer artifacts.

Do not interpret the roadmap or logical ERD as evidence that these features already exist.

## Technology baseline

| Area | Technology |
|---|---|
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Backend | Python 3.12, FastAPI, Uvicorn |
| Database | PostgreSQL 17 |
| ORM | SQLAlchemy 2.x |
| Schema migrations | Alembic |
| Database driver | psycopg 3 |
| Tests | pytest, HTTPX |
| Local runtime | Docker Compose |
| CI | GitHub Actions |
| Network study | Cisco Packet Tracer (illustrative documentation only) |

Changes to the approved stack require a documented and reviewed Architecture Decision Record (ADR).

## Repository layout

    UG-SafeTrack/
    ├── .github/
    │   └── workflows/
    │       └── ci.yml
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
    │   ├── STAGE0_VALIDATION_REPORT.md
    │   └── UG-SafeTrack_Project_Charter_v1.0.md
    ├── frontend/
    ├── network/
    ├── simulator/
    ├── tests/
    ├── .env.example
    ├── docker-compose.yml
    ├── pytest.ini
    └── requirements-dev.txt

The layout above describes the current Stage 0 scaffold. New directories and files will be added as their milestones are approved.

## Prerequisites

For local development, install Git, Python 3.12, and Docker Engine/Desktop with the Docker Compose v2 plugin.

Docker Compose is the supported path for running PostgreSQL and the backend containers. Running pytest directly requires Python dependencies from requirements-dev.txt.

## Quick start with Docker Compose

1. Clone the repository and enter its directory:

       git clone https://github.com/its-reinold/UG-SafeTrack.git
       cd UG-SafeTrack

2. Create the local environment file.

   Windows PowerShell:

       Copy-Item .env.example .env

   Linux / macOS:

       cp .env.example .env

3. Start the services:

       docker compose up --build -d

4. Check container status:

       docker compose ps

5. Open http://localhost:8000/health. The expected response is:

       {"status":"ok"}

6. Inspect logs when needed:

       docker compose logs -f backend
       docker compose logs -f db

7. Stop the services:

       docker compose down

To remove the local PostgreSQL data volume as well, use docker compose down -v. **This deletes local database data.** Do not use it when you need to retain your development database.

### Environment configuration

The repository contains .env.example with disposable local-development values. Copy it to .env for local use. The .env file must remain untracked and must never contain production credentials in a public repository.

The Compose configuration requires POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD, and DATABASE_URL. APP_PORT controls the host port for the backend and defaults to 8000.

On the current `main` baseline, `GET /health` checks process liveness only. It does **not** query PostgreSQL and must not be treated as a database-readiness check. The separate Draft PR #2 proposes `GET /ready` for that purpose.

## Run tests locally

Create and activate a virtual environment, then install development dependencies.

Windows PowerShell:

    py -3.12 -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install --upgrade pip
    python -m pip install -r requirements-dev.txt
    python -m pytest -q

Linux / macOS:

    python3.12 -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    python -m pip install -r requirements-dev.txt
    python -m pytest -q

The current `main` test suite contains one test for the `GET /health` response. It does not yet test business rules, authentication, authorization, migrations, or end-to-end workflows. Draft PR #2 adds three liveness/readiness tests, including a PostgreSQL-backed readiness test in CI; these are not yet part of `main`.

## Architecture and specifications

Read these documents before changing the corresponding area:

- [Project Charter](docs/UG-SafeTrack_Project_Charter_v1.0.md)
- [System Specification](docs/SPEC.md)
- [Logical ERD](docs/ERD.md)
- [Logical Architecture](docs/ARCHITECTURE.md)
- [Stage 0 Validation Report](docs/STAGE0_VALIDATION_REPORT.md)
- [Development Workflow](docs/DEVELOPMENT_WORKFLOW.md)
- [Implementation Roadmap](docs/IMPLEMENTATION_ROADMAP.md)
- [Architecture Decision Records](docs/adr/README.md)

The system is described by five logical layers: frontend web application; REST API and backend services; business logic and event processing; database and persistent storage; and RFID/checkpoint simulation event source.

Access state (INSIDE / OUTSIDE) and last-detected checkpoint are separate concepts. Tracking events must not change access state. Rejected access attempts must be retained where the specification requires them, but must not change derived access state.

## Development and contribution workflow

- Read docs/DEVELOPMENT_WORKFLOW.md before making changes.
- Follow docs/IMPLEMENTATION_ROADMAP.md and its milestone gates.
- Record approved design decisions in docs/adr/.
- Use a scoped branch and pull request for each coherent milestone.
- Run applicable tests and report commands/results honestly.
- Keep documentation synchronized with code and migrations.
- Never commit secrets, real employee data, or production operational details.

## Safety and data boundary

- Use synthetic personnel, tag, site, zone, checkpoint, and event data only.
- Do not use internal company information, real personnel records, credentials, or actual mine layouts.
- Do not imply integration with Freeport, GBC, Kucing Liar, mine control systems, real RFID readers, or production infrastructure.
- Use wording such as **last detected checkpoint**, not **current live location**.
- Display incident/personnel status as application information, not verified physical safety.
- Do not use the prototype to make operational safety, evacuation, or dispatch decisions.

## License and project maturity

No license has been declared in this repository yet. Do not assume the code is licensed for third-party reuse until a license file is added.

This is an evolving portfolio project. The current Stage 0 scaffold is not a production deployment.
