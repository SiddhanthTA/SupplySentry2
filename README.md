# SupplySentry2

SupplySentry2 is the development workspace for the SupplySentry2 project.

This repository currently contains the **application foundation**:

- React + Vite frontend
- FastAPI backend
- PostgreSQL with PostGIS
- SQLAlchemy database access
- Alembic migration setup
- Docker Compose development environment
- Initial API tests and GitHub Actions checks

The project domain, transport coverage, data sources, and agent responsibilities will be defined before those features are implemented. No API keys or paid AI services are required to run this starter.

## 1. Prerequisites

Install or have these running:

- Git
- Docker Desktop with the Docker Engine running
- Visual Studio Code

Optional for running services directly on Windows rather than in Docker:

- Python 3.12
- Node.js 24 and npm

The full development stack can run through Docker Compose, so local Python and Node installations are not required just to start the application.

## 2. First-time setup on Windows

Open PowerShell and choose a location for your project. For example:

~~~powershell
New-Item -ItemType Directory -Path D:\Projects -Force
Set-Location D:\Projects
git clone https://github.com/SiddhanthTA/SupplySentry2.git
code .\SupplySentry2
~~~

The git clone command creates the SupplySentry2 folder. You do not need to create the project folder manually in VS Code first.

If the code command is not recognized, open VS Code, choose **File → Open Folder**, and select D:\Projects\SupplySentry2.

## 3. Configure environment variables

In the VS Code terminal, make sure the current directory is the repository root, then run:

~~~powershell
Copy-Item .env.example .env
~~~

Open .env. Change POSTGRES_PASSWORD from the example value to a local development password. For this starter, use letters, numbers, and underscores so the password can safely appear in the PostgreSQL connection URL. Keep the DATABASE_URL password in sync if you plan to run the backend directly on Windows.

The .env file is ignored by Git. Only .env.example is committed. Do not put real credentials, API keys, or tokens in source files.

For the Compose stack, the database connection inside Docker uses the service name db and container port 5432. The Windows host connects to the database on port 5433 by default.

## 4. Start the complete development stack

Make sure Docker Desktop is running. From the repository root:

~~~powershell
docker compose up --build
~~~

The first run builds the backend and frontend images and downloads the database image if it is not already present. Keep this terminal open while developing.

Open these URLs:

| Component | Address |
|---|---|
| Frontend | http://localhost:5173 |
| Backend root | http://localhost:8000 |
| Interactive API docs | http://localhost:8000/docs |
| API health | http://localhost:8000/api/v1/health |
| Database + PostGIS health | http://localhost:8000/api/v1/health/db |
| PostgreSQL from Windows | localhost:5433 |

The database health endpoint checks both the PostgreSQL connection and the PostGIS extension.

To stop the services without deleting database data, press **Ctrl+C** and run:

~~~powershell
docker compose down
~~~

The named database volume is preserved. To start everything again, use docker compose up.

**Warning:** docker compose down -v deletes the Compose-managed volumes, including the database data. Do not use it unless you intentionally want to reset the database.

## 5. Run backend locally (optional)

Use this option when you want to run/debug FastAPI on Windows while PostgreSQL remains in Docker.

Start only the database from the repository root:

~~~powershell
docker compose up -d db
~~~

Create the virtual environment and install development dependencies:

~~~powershell
Set-Location backend
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
~~~

The backend reads the root .env file. Its DATABASE_URL should use localhost:5433.

Run tests from the repository root:

~~~powershell
py -3.12 -m pytest
~~~

Run the linter:

~~~powershell
py -3.12 -m ruff check backend
~~~

## 6. Run frontend locally (optional)

With the backend available at http://localhost:8000, open another terminal:

~~~powershell
Set-Location frontend
npm install
npm run dev
~~~

Vite proxies /api requests to the backend at http://localhost:8000.

Create a production frontend build with:

~~~powershell
npm run build
~~~

## 7. Database migrations

SQLAlchemy models belong in backend/app/models. The shared declarative base is in backend/app/db/base.py.

After defining database models, generate and apply a migration from the backend directory:

~~~powershell
alembic revision --autogenerate -m "describe the schema change"
alembic upgrade head
~~~

Review generated migration files before applying them. Do not edit the database schema manually and forget to create a migration.

## 8. Repository safety

- Never commit .env, passwords, tokens, private keys, or personal data.
- Do not delete Docker volumes as a routine cleanup step.
- Use docker compose down for normal shutdown.
- Keep configuration in environment variables and .env.example.
- Add tests when introducing new backend behavior.
- Review generated database migrations before running them.

## 9. Current implementation boundary

This is a runnable foundation, not the completed SupplySentry2 product. The initial screen verifies that the frontend can reach the API. The database connection can be checked separately through the database health endpoint.

The following are intentionally not implemented yet:

- Domain entities and business workflows
- External data-source integrations
- Agent orchestration and LLM integration
- Authentication and authorization
- Production deployment configuration

These should be added after the project requirements and architecture are agreed upon.
