# Implementation Status

This page tracks what the codebase currently supports. Use it before writing docs, tests, or implementation plans so you do not assume future design is already live.

## Implemented

### Backend Foundation

- FastAPI app factory in `apps/backend/app/main.py`.
- Health endpoint at `GET /api/health` with a real database ping.
- `ServiceError` mapped to JSON error responses.
- Pydantic schemas in `apps/backend/app/api/schemas.py`.
- Lazy SQLAlchemy engine/session creation so tests can override `get_session` without requiring runtime database credentials during import.

### Persistence Foundation

- SQLAlchemy 2 typed models for:
  - companies,
  - documents,
  - document chunks,
  - ingestion jobs,
  - retrieval traces,
  - chat sessions,
  - chat messages,
  - citations.
- Repositories for:
  - company upsert,
  - document upsert,
  - chunk replacement,
  - ingestion job creation,
  - trace creation and lookup.
- Alembic migration environment rooted at `apps/backend/alembic`.
- Supabase-oriented runtime database settings:
  - `DATABASE_URL`,
  - `DIRECT_DATABASE_URL`,
  - `MIGRATION_DATABASE_URL`.
- SQLite foreign-key enforcement in tests only.
- Mutable JSON persistence tests.

### Fixture Ingestion

- Deterministic fixture file for NVIDIA 2025 10-K excerpt.
- Parser for `Business`, `Risk Factors`, and `Management Discussion and Analysis`.
- Chunker that produces three deterministic chunks.
- `IngestionService.ingest_fixture_company(...)`.
- `POST /api/ingest/company`.
- `GET /api/ingest/jobs/{job_id}`.
- Validation-error jobs for unsupported tickers and filters that exclude the fixture.

### Company Coverage API

- `GET /api/companies`.
- One row per indexed company with:
  - ticker, name, and cik,
  - document count,
  - chunk count,
  - metric count,
  - latest filing date,
  - latest successful ingestion timestamp,
  - latest linked ingestion status.
- Excludes validation-error ingestion jobs that never created a company or document record.

### RAG, Chat, And Traces

- Deterministic retrieval modules for:
  - metadata-filtered chunk lookup,
  - keyword-overlap scoring,
  - simple relevance gating,
  - evidence payload assembly,
  - citation-id validation.
- `POST /api/chat`.
- `GET /api/traces/{trace_id}`.
- Grounded fixture answer for supported NVDA risk questions.
- Insufficient-evidence response for unsupported vertical-slice questions.
- A supported-question gate prevents weak single-term overlaps from receiving the fixed risk answer.
- Chat traces persist input, filters, candidates, final evidence, output, citation validation, metrics, and errors.
- Chat and citation history tables remain modeled but are not populated by this task.

### Tests

Current backend test command:

```powershell
cd apps/backend
D:\personal-project\.venv\Scripts\python.exe -m pytest -q
```

Expected current result:

```text
31 passed
```

## Partially Implemented

### Frontend

Implemented:

- Next.js app shell and primary navigation.
- Root page redirect.
- `/companies` coverage table with the `Ingest NVDA fixture` action.
- `/research` analyst workspace with fixed NVDA filters, answer panel, trace link, and citation drawer.
- `/traces` helper route and `/traces/[traceId]` trace inspector.
- Frontend API client and shared response types for companies, chat, citations, and traces.
- Frontend component tests for company coverage, research chat, citation drawer, and trace details.
- `vitest.config.ts` and `vitest.setup.ts` for jsdom and jest-dom integration.
- `package.json` scripts for frontend dev and test entry points.

Not implemented:

- Report workspace routes.
- Comparison workspace routes.
- Evaluation dashboard routes.
- Search across multiple companies or filing types in the frontend.

### Docker Compose

Implemented:

- Backend Dockerfile.
- Frontend Dockerfile.
- Compose services for backend and frontend.
- Compose env-file layering with `.env.example` defaults and optional `.env` overrides.
- Docker-safe frontend-to-backend routing via `INTERNAL_API_URL`.
- Root `README.md` for the vertical-slice setup and demo flow.

Not implemented:

- Verified end-to-end demo startup in this repository still depends on a local Docker daemon and real Supabase credentials.
- Automated Supabase provisioning.
- Worker service.
- Local pgvector container.

## Designed But Not Implemented

### Real SEC Ingestion

Planned behavior:

- Resolve ticker to CIK.
- Fetch SEC submissions and filing documents.
- Parse real filing text.
- Store CompanyFacts metrics.
- Queue or run longer ingestion jobs outside request-response paths.

### Embeddings And pgvector

Planned behavior:

- Generate embeddings for document chunks.
- Store vector embeddings.
- Use hybrid keyword and vector retrieval.
- Mark chunks `embedding_status: succeeded` only after embedding succeeds.

## Deferred

- Authentication and authorization.
- Production deployment.
- Fine-tuning.
- Live news or private document ingestion.
- Investment advice or trading recommendations.
- Multi-tenant data isolation.

## Maintenance Rule

When code changes, update the page that owns the reader task:

| Change | Update |
| --- | --- |
| New endpoint or response field | `api-reference.md` |
| New table, relationship, or repository rule | `data-model.md` |
| New ingestion source or parser behavior | `fixture-ingestion.md` or a new ingestion page |
| RAG implementation change | `rag-methodology.md` |
| Setup, test, or service command change | `local-development.md` |
| Feature completion or deferral | `implementation-status.md` |
