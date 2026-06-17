# Local Development

This page helps maintainers run and verify the current project.

## Prerequisites

- Python 3.12 or newer
- Node.js for the frontend workspace
- Docker, only if you want the PostgreSQL container
- PowerShell on Windows for the commands shown below

The current repo already uses a local virtual environment at:

```text
D:\personal-project\.venv
```

The repo does not vendor frontend dependencies. Install Node packages before any `next` or `vitest` command:

```powershell
npm install
```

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
14 passed
```

You may see this existing warning:

```text
StarletteDeprecationWarning: Using httpx with starlette.testclient is deprecated; install httpx2 instead.
```

The warning comes from the FastAPI/Starlette test client dependency stack. It does not indicate a failing test.

## Run Focused Test Groups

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

## Run The Backend App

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
  "version": "local"
}
```

Important: the current app does not run migrations or create tables automatically. The API tests create tables in an in-memory SQLite database. Running ingestion against a persistent local database requires tables to exist first.

## Run PostgreSQL Container

The current `docker-compose.yml` defines only PostgreSQL:

```powershell
docker compose up postgres
```

The service uses:

| Variable | Value |
| --- | --- |
| Database | `company_intelligence` |
| User | `postgres` |
| Password | `postgres` |
| Port | `5432` |

The backend and frontend Docker services are planned but not implemented yet.

## Frontend Commands

The frontend is scaffolded with Next.js.

Run frontend dev server:

```powershell
npm run frontend:dev
```

Run frontend tests:

```powershell
npm run frontend:test
```

Current frontend status:

- The checked-in UI contains only a redirect from `/` to `/companies` and a minimal placeholder page.
- `npm run frontend:dev` requires `npm install` first. In the current workspace snapshot, it fails before that step because `next` is not installed locally yet.
- `npm run frontend:test` is a placeholder script today. The repo does not yet include frontend test files, so even after dependencies are installed there is no real frontend test suite to run.

The full analyst workspace UI is planned for later tasks.

## Environment Variables

Use `.env.example` as the local configuration template.

| Variable | Purpose | Current note |
| --- | --- | --- |
| `DATABASE_URL` | SQLAlchemy database URL. | Defaults to PostgreSQL in `.env.example`; app settings default to SQLite if no env file is loaded. |
| `SEC_USER_AGENT` | Required user agent for future SEC calls. | Live SEC calls are not implemented yet. |
| `LLM_BASE_URL` | OpenAI-compatible model base URL. | RAG is not implemented yet. |
| `LLM_API_KEY` | Model provider key. | Use a placeholder for local mock work. |
| `CHAT_MODEL` | Chat model name. | Planned for RAG. |
| `EMBEDDING_MODEL` | Embedding model name. | Planned for vector retrieval. |
| `USE_MOCK_PROVIDERS` | Enables deterministic provider behavior. | Planned for RAG tests. |
| `NEXT_PUBLIC_API_URL` | Frontend API base URL. | Planned for frontend API client. |

## Test Database Behavior

Backend tests use in-memory SQLite.

The shared `client` fixture in `apps/backend/tests/conftest.py` uses:

- `StaticPool`, so all TestClient threads share one in-memory database connection,
- `check_same_thread=False`, so Starlette's worker thread can use the connection,
- `PRAGMA foreign_keys=ON`, so SQLite enforces relationships during tests.

This setup prevents the common `no such table` failure caused by separate in-memory SQLite connections.
