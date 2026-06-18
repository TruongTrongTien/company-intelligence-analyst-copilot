# Local Development

This page helps maintainers run and verify the current project.

## Prerequisites

- Python 3.12 or newer
- Node.js for the frontend workspace
- A Supabase project if you want persistent runtime data
- Docker, only if you want to run the backend and frontend in containers
- PowerShell on Windows for the commands shown below

The current repo already uses a local virtual environment at:

```text
D:\personal-project\.venv
```

The repo does not vendor frontend dependencies. Install Node packages before any `next` or `vitest` command:

```powershell
npm install
```

## Configure Supabase

Copy `.env.example` to `.env` and fill in your Supabase values.

Use these connection roles:

- `DATABASE_URL`: session pooler URL for the default runtime connection.
- `DIRECT_DATABASE_URL`: optional direct Postgres URL for long-lived runtimes when your environment supports it.
- `MIGRATION_DATABASE_URL`: transaction pooler URL for Alembic schema bootstrap.

Important: the backend no longer falls back to a local SQLite file for runtime use. If `DATABASE_URL` is missing, the runtime health check will fail and database-backed routes will not work.

## Install Backend Dependencies

From the repo root:

```powershell
D:\personal-project\.venv\Scripts\python.exe -m pip install -e ".[test]"
```

The backend dependencies are declared in `pyproject.toml`.

## Run Backend Tests

From `apps/backend`:

```powershell
cd apps/backend
D:\personal-project\.venv\Scripts\python.exe -m pytest -q
```

Expected current result:

```text
31 passed
```

You may see this existing warning:

```text
StarletteDeprecationWarning: Using httpx with starlette.testclient is deprecated; install httpx2 instead.
```

The warning comes from the FastAPI/Starlette test client dependency stack. It does not indicate a failing test.

## Run Focused Test Groups

Company coverage contract:

```powershell
cd apps/backend
D:\personal-project\.venv\Scripts\python.exe -m pytest tests/test_companies_contract.py -q
```

Health contract:

```powershell
cd apps/backend
D:\personal-project\.venv\Scripts\python.exe -m pytest tests/test_health_contract.py -q
```

Repository and model behavior:

```powershell
cd apps/backend
D:\personal-project\.venv\Scripts\python.exe -m pytest tests/test_models_and_repositories.py -q
```

Fixture ingestion:

```powershell
cd apps/backend
D:\personal-project\.venv\Scripts\python.exe -m pytest tests/test_fixture_ingestion.py tests/test_ingestion_contract.py -q
```

RAG, chat, and trace contracts:

```powershell
cd apps/backend
D:\personal-project\.venv\Scripts\python.exe -m pytest tests/test_rag_unit.py tests/test_chat_contract.py tests/test_trace_contract.py -q
```

## Run The Backend App

Before using a persistent database, apply the Alembic schema:

```powershell
cd D:\personal-project
$env:MIGRATION_DATABASE_URL="<your transaction pooler URL>"
D:\personal-project\.venv\Scripts\alembic.exe upgrade head
```

This command creates the current schema tracked in `apps/backend/alembic/versions/20260617_0001_initial_schema.py`.

The backend can run with Uvicorn:

```powershell
cd apps/backend
D:\personal-project\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Health check:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/health
```

Expected response:

```json
{
  "status": "healthy",
  "database": "ready",
  "version": "configured"
}
```

If the runtime database cannot be reached, the route returns HTTP `503` with:

```json
{
  "status": "degraded",
  "database": "unavailable",
  "version": "configured"
}
```

Important: the current app does not run migrations automatically at startup. Tests still create tables directly in in-memory SQLite for speed, but persistent runtime use requires `alembic upgrade head` first.

## Run App Containers

The current `docker-compose.yml` starts backend and frontend services only. Supabase remains external, and Compose loads placeholder values from `.env.example` before applying any real overrides from `.env`.

```powershell
docker compose up --build
```

Requirements:

- `.env.example` stays in the repo as the documented baseline configuration.
- `.env` should exist with valid Supabase credentials if you want the backend health check and database-backed routes to succeed.
- The Alembic schema has already been applied to the target database.

Container-specific notes:

- The frontend container overrides `INTERNAL_API_URL` to `http://backend:8000` so Next.js server-side fetches reach the backend service over the Compose network.
- The browser still uses `NEXT_PUBLIC_API_URL`, which defaults to `http://localhost:8000`.
- The frontend waits for the backend container healthcheck before it starts, but the backend healthcheck still depends on a reachable configured database.
- After the services start, verify the demo flow from the README:
  - `http://localhost:8000/api/health` returns a healthy response when the configured database is reachable.
  - `http://localhost:3000/companies` loads the analyst workspace.
  - The `Ingest NVDA fixture` action succeeds before opening `/research`.
  - The seeded risk question returns a grounded answer with citation `C1`.
  - The trace link opens the stored trace details page.

## Frontend Commands

The frontend now includes the compact analyst workspace for company coverage, research chat, citation inspection, and trace review.

Run frontend dev server:

```powershell
npm run frontend:dev
```

Run frontend tests:

```powershell
npm run frontend:test
```

Current frontend status:

- `/` redirects to `/companies`.
- `/companies` shows the coverage table and the `Ingest NVDA fixture` action.
- `/research` renders the fixed NVDA risk-question workspace and citation drawer.
- `/traces/[traceId]` renders the trace inspector for stored chat traces.
- `npm run frontend:test` runs the current frontend component suite and should report `7 passed`.
- `npm exec tsc -- -p apps/frontend/tsconfig.json --noEmit` verifies the frontend TypeScript workspace without emitting build output.

## Environment Variables

Use `.env.example` as the local configuration template.

| Variable | Purpose | Current note |
| --- | --- | --- |
| `DATABASE_URL` | Default runtime SQLAlchemy URL. | Use the Supabase session pooler URL on the free tier. |
| `DIRECT_DATABASE_URL` | Optional direct runtime SQLAlchemy URL. | Prefer this for long-lived runtimes when direct access is available. |
| `MIGRATION_DATABASE_URL` | Alembic schema-management URL. | Use the Supabase transaction pooler URL. |
| `SEC_USER_AGENT` | Required user agent for future SEC calls. | Live SEC calls are not implemented yet. |
| `LLM_BASE_URL` | OpenAI-compatible model base URL. | Not used by the deterministic Task 5 chat slice yet. |
| `LLM_API_KEY` | Model provider key. | Use a placeholder for local mock work. |
| `CHAT_MODEL` | Chat model name. | Planned for future LLM-backed RAG. |
| `EMBEDDING_MODEL` | Embedding model name. | Planned for vector retrieval. |
| `USE_MOCK_PROVIDERS` | Enables deterministic provider behavior. | The current chat path is deterministic without external providers. |
| `INTERNAL_API_URL` | Server-side frontend API base URL. | Defaults to localhost for local dev and is overridden to `http://backend:8000` in Docker Compose. |
| `NEXT_PUBLIC_API_URL` | Frontend API base URL. | Used by the analyst workspace API client for companies, ingestion, chat, and traces. |

## Test Database Behavior

Backend tests use in-memory SQLite.

The shared `client` fixture in `apps/backend/tests/conftest.py` uses:

- `StaticPool`, so all TestClient threads share one in-memory database connection,
- `check_same_thread=False`, so Starlette's worker thread can use the connection,
- `PRAGMA foreign_keys=ON`, so SQLite enforces relationships during tests.

This setup prevents the common `no such table` failure caused by separate in-memory SQLite connections.
