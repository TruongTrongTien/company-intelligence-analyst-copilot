# Company Intelligence Analyst Copilot

Company Intelligence Analyst Copilot is a fixture-backed vertical slice for cited company research over SEC-style filings, with deterministic ingestion, retrieval, chat, and trace inspection.

## Local Setup

1. Install backend dependencies:

```powershell
D:\personal-project\.venv\Scripts\python.exe -m pip install -e ".[test]"
```

2. Install frontend dependencies:

```powershell
npm install
```

3. Copy the environment template and fill in your Supabase credentials:

```powershell
Copy-Item .env.example .env
```

4. Apply the database schema before starting the app services:

```powershell
$env:MIGRATION_DATABASE_URL="<your Supabase transaction pooler URL>"
D:\personal-project\.venv\Scripts\alembic.exe upgrade head
```

5. Start the demo stack:

```powershell
docker compose up --build
```

The Compose file loads placeholder defaults from `.env.example`, then applies any real overrides from `.env`. The frontend container uses `INTERNAL_API_URL=http://backend:8000` for server-side requests and `NEXT_PUBLIC_API_URL=http://localhost:8000` for browser requests. The frontend service waits for the backend healthcheck before it starts, but the backend still needs a reachable database before the full demo flow can succeed.

## Environment Variables

| Variable | Purpose |
| --- | --- |
| `DATABASE_URL` | Runtime SQLAlchemy connection, usually the Supabase session pooler URL. |
| `DIRECT_DATABASE_URL` | Optional direct Postgres runtime connection for long-lived sessions. |
| `MIGRATION_DATABASE_URL` | Alembic migration connection, usually the Supabase transaction pooler URL. |
| `SEC_USER_AGENT` | Required user agent for future SEC requests. |
| `LLM_BASE_URL` | OpenAI-compatible provider base URL for future live model work. |
| `LLM_API_KEY` | Provider credential placeholder for local configuration. |
| `CHAT_MODEL` | Planned future chat model name. |
| `EMBEDDING_MODEL` | Planned future embedding model name. |
| `USE_MOCK_PROVIDERS` | Keeps the vertical slice on deterministic mock behavior. |
| `INTERNAL_API_URL` | Server-side frontend API base URL. Compose overrides this to `http://backend:8000`. |
| `NEXT_PUBLIC_API_URL` | Browser-facing frontend API base URL. Defaults to `http://localhost:8000`. |

## Demo Steps

1. Start the services with `docker compose up --build`.
2. Wait for the backend healthcheck to pass, then open [http://localhost:3000/companies](http://localhost:3000/companies).
3. Click `Ingest NVDA fixture`.
4. Open [http://localhost:3000/research](http://localhost:3000/research) and ask `What are NVIDIA's main risks from the latest 10-K?`.
5. Open citation `C1` in the citation drawer.
6. Follow the trace link to inspect the stored evidence and citation validation payload.

## Verification Commands

Backend tests:

```powershell
cd apps/backend
D:\personal-project\.venv\Scripts\python.exe -m pytest -q
```

Frontend tests:

```powershell
npm run frontend:test
```

## Limitations

- Fixture data only; no live SEC ingestion is implemented in this slice.
- The demo depends on a user-supplied Supabase database with the Alembic schema already applied.
- The answer path uses deterministic mock-provider behavior rather than a live model.
- The project is for research workflow demos only and does not provide investment advice.
