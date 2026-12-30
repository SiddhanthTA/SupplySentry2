# SupplySentry2

**Project:** Multi-Agent Supply Chain Risk Monitoring and Decision Support System  
**Current phase:** Phase 1, database foundation and synthetic baseline  
**Implementation branch:** `phase-3/implementation`

SupplySentry2 is being built as a supply-chain risk monitoring and decision-support platform for an electric-vehicle manufacturer. Phase 1 establishes its database foundation and a reproducible, fictional EV supply-chain dataset. It does **not** yet implement live risk monitoring or the four-agent workflow.

## Phase 1 status

<text>Implemented and validated scope is documented in [the Phase 1 implementation close-out](docs/architecture/phase-1-implementation-closeout.md).</text>

The current implementation includes:

- React 19 + Vite frontend development shell.
- FastAPI backend and health endpoints.
- PostgreSQL 17 with PostGIS 3.7 through Docker Compose.
- SQLAlchemy models covering 20 Phase 1 tables and Alembic migrations.
- WGS 84 spatial helpers, integrity guards and GiST indexes.
- An 11-entry source metadata catalogue, kept separate from real source observations and provider permissions.
- Record provenance and input-lineage validation.
- The fictional **VoltEdge Motors** manufacturer, 11 fictional suppliers and six EV material groups.
- A 19-node facility/planning network, 16 single-mode routes and synthetic operational records.
- Idempotent seed commands and automated backend, database and frontend checks.

The VoltEdge dataset contains **139 domain/catalogue records**: 11 source-catalogue rows, 49 company/supplier-network records and 79 operational records. Provenance rows are additional and are not included in that count.

### Important data boundary

VoltEdge, its suppliers, commercial relationships, capacities, shipment records, times, inventory and scenarios are synthetic fixtures. They are not evidence about real companies or cargo movements.

The 19 facility/planning nodes deliberately have no invented coordinates, and the route records have no fabricated route geometries. Chennai Port and Kamarajar Port are separate records. The source catalogue contains metadata only: no provider snapshots or real source records are seeded, no provider APIs are called by the seed process, and no source is pre-approved for production integration.

## Repository layout

| Path | Purpose |
|---|---|
| `backend/app/models/` | SQLAlchemy models and controlled enums |
| `backend/app/seeds/` | Source catalogue and VoltEdge synthetic seed datasets |
| `backend/app/services/provenance.py` | Provenance creation and lineage checks |
| `backend/app/spatial/geometry.py` | WGS 84 geometry builders and query helpers |
| `backend/migrations/` | Alembic environment and schema revisions |
| `backend/tests/` | Model, migration, spatial, source, provenance and seed tests |
| `frontend/` | React/Vite application shell |
| `docs/architecture/` | Database design and implementation records |
| `.github/workflows/ci.yml` | GitHub Actions validation pipeline |

## Prerequisites

For the Docker-based development stack:

- Git
- Docker Desktop with the Docker Engine running
- Visual Studio Code (recommended)

For running Python tools directly on Windows:

- Python 3.12
- Node.js 24 and npm if running/building the frontend outside Docker

The Compose stack runs PostgreSQL/PostGIS, FastAPI and the Vite development server in containers.

## First-time setup on Windows

Open PowerShell and clone the repository:

```powershell
New-Item -ItemType Directory -Path D:\Projects -Force
Set-Location D:\Projects
git clone https://github.com/SiddhanthTA/SupplySentry2.git
Set-Location .\SupplySentry2
```

Create the local environment file:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and replace the example `POSTGRES_PASSWORD` with a local development password. Keep the password in `DATABASE_URL` in sync for commands run directly on Windows. Use letters, numbers and underscores to avoid URL-encoding problems in this local setup.

The `.env` file is ignored by Git. Never commit credentials, tokens or API keys.

## Start the Docker development stack

From the repository root:

```powershell
docker compose up --build -d
```

Apply the database migrations and seed the complete Phase 1 dataset:

```powershell
docker compose exec backend python -m alembic upgrade head
docker compose exec backend python -m app.seeds.seed_all
```

The combined seed is repeatable. Running it again should report existing records rather than create duplicates or reset manually reviewed values. It makes no external provider requests.

Open these local endpoints:

| Component | Address |
|---|---|
| Frontend | http://localhost:5173 |
| Backend root | http://localhost:8000 |
| Interactive API documentation | http://localhost:8000/docs |
| API health | http://localhost:8000/api/v1/health |
| PostgreSQL + PostGIS health | http://localhost:8000/api/v1/health/db |
| PostgreSQL from Windows | localhost:5433 |

The database health endpoint checks PostgreSQL connectivity and confirms that PostGIS is available. The current frontend is an application shell, not the future risk-monitoring dashboard.

Stop the stack without deleting database data:

```powershell
docker compose down
```

The named database volume is preserved. **Do not use `docker compose down -v`** unless you intentionally want to delete the Compose-managed database and frontend dependency volumes.

## Run the backend directly on Windows (optional)

Keep PostgreSQL in Docker, but run the backend and tests with a local Python 3.12 virtual environment. From the repository root:

```powershell
docker compose up -d db
py -3.12 -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install --upgrade pip
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements-dev.txt
```

Run migrations and the combined seed from the backend directory:

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m app.seeds.seed_all
Set-Location ..
```

The backend reads the repository-root `.env` file. When running directly on Windows, its `DATABASE_URL` should use `localhost:5433`.

## Run tests and lint

The PostgreSQL integration tests are skipped unless explicitly enabled. Run the full suite against your intended local development/test database:

```powershell
$env:RUN_DATABASE_MIGRATION_TESTS = "1"
$env:TEST_DATABASE_URL = "postgresql+psycopg://supplysentry:<password>@localhost:5433/supplysentry2"
backend\.venv\Scripts\python.exe -m pytest -q
backend\.venv\Scripts\python.exe -m ruff check backend
```

Replace `<password>` with the same local password configured in `.env`. Use a database intended for development/testing, not a production database. The integration checks run inside rollback-safe test transactions, but should still be pointed only at the database you intend to test.

For a frontend production build when Node.js 24 is installed locally:

```powershell
Set-Location frontend
npm install
npm run build
Set-Location ..
```

## Migrations

SQLAlchemy models are in `backend/app/models/`; the shared declarative base is in `backend/app/db/base.py`. Migration files live in `backend/migrations/versions/`.

After a schema change, create and review a migration from the `backend` directory:

```powershell
python -m alembic revision --autogenerate -m "describe the schema change"
python -m alembic upgrade head
python -m alembic check
```

Review every generated migration before applying it. Do not make manual database schema changes without a corresponding migration.

## Continuous integration

The GitHub Actions workflow runs two jobs:

**Backend**
- Python 3.12 with Ruff linting.
- PostgreSQL with PostGIS 17/3.7.
- Migration upgrade, downgrade to base, re-upgrade and ORM/schema consistency check.
- The complete pytest suite with PostgreSQL integration tests enabled.

**Frontend**
- Node.js 24.
- Dependency installation and production Vite build.

A green workflow verifies the checks above. It does not imply that provider permissions have been granted, that real data has been integrated, or that the future predictive system has been validated.

## Current implementation boundary

Phase 1 is complete as a database and synthetic-data foundation. The following remain outside this phase:

- Live source retrieval, recurring collection, provider snapshots and source-record ingestion.
- Provider-specific permission and licence approval for the intended use.
- Real supplier-site discovery, authoritative facility coordinates and validated route geometries.
- Freight traffic, HGV legality, flight operations and vessel tracking.
- Agent 1–4 orchestration, LLM integration, event extraction and risk/exposure calculations.
- Disruption simulation, decision optimization, authentication and the full monitoring dashboard.
- Production deployment and operational security hardening.

Those capabilities require their own design, permissions and validation. Do not treat synthetic fixtures or a successful Phase 1 test suite as proof of real-world predictive accuracy.

## Architecture and implementation documents

- [Phase 1 database design](docs/architecture/phase-1-database-design.md)
- [VoltEdge synthetic supplier network](docs/architecture/voltedge-synthetic-company-and-suppliers.md)
- [VoltEdge facilities, transport and operations](docs/architecture/voltedge-facilities-transport-and-operations.md)
- [PostGIS implementation](docs/architecture/postgis-implementation.md)
- [Source registry and provenance](docs/architecture/source-registry-and-provenance.md)
- [Phase 1 implementation close-out](docs/architecture/phase-1-implementation-closeout.md)

Phase 2 research remains on `phase-2/source-feasibility`; the implementation work in this phase is isolated on `phase-3/implementation`.
