# Implementation Status

This page tracks what the codebase currently supports. Use it before writing docs, tests, or implementation plans so you do not assume future design is already live.

## Implemented

### Backend Foundation

- FastAPI app factory in `apps/backend/app/main.py`.
- Static health endpoint at `GET /api/health`.
- `ServiceError` mapped to JSON error responses.
- Pydantic schemas in `apps/backend/app/api/schemas.py`.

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
- SQLite foreign-key enforcement in tests.
- Mutable JSON persistence tests.

### Fixture Ingestion

- Deterministic fixture file for NVIDIA 2025 10-K excerpt.
- Parser for `Business`, `Risk Factors`, and `Management Discussion and Analysis`.
- Chunker that produces three deterministic chunks.
- `IngestionService.ingest_fixture_company(...)`.
- `POST /api/ingest/company`.
- `GET /api/ingest/jobs/{job_id}`.
- Validation-error jobs for unsupported tickers and filters that exclude the fixture.

### Tests

Current backend test command:

```powershell
cd apps/backend
D:\personal-project\.venv\Scripts\python.exe -m pytest -q
```

Expected current result:

```text
14 passed
```

## Partially Implemented

### Frontend

Implemented:

- Next.js app shell files.
- Root page redirect.
- Minimal `/companies` placeholder page.
- `package.json` scripts for frontend dev and test entry points.

Not implemented:

- Installed frontend dependencies in the repo workspace.
- Frontend test files.
- API client.
- Company table.
- Research chat UI.
- Citation drawer.
- Trace view.

### Docker Compose

Implemented:

- PostgreSQL service using `pgvector/pgvector:pg17`.

Not implemented:

- Backend Dockerfile.
- Frontend Dockerfile.
- Backend service in Compose.
- Frontend service in Compose.

## Designed But Not Implemented

### Company Coverage API

Planned endpoint:

```text
GET /api/companies
```

Planned behavior:

- Return one row per indexed company.
- Include document count, chunk count, metric count, latest filing date, latest successful ingestion time, and ingestion status.

### RAG And Chat

Planned endpoint:

```text
POST /api/chat
```

Planned behavior:

- Filter chunks by ticker, filing type, section, and date.
- Retrieve deterministic evidence for the vertical slice.
- Return a grounded answer with citations.
- Return insufficient evidence for unsupported questions.
- Persist a retrieval trace.

### Trace API

Planned endpoint:

```text
GET /api/traces/{trace_id}
```

Planned behavior:

- Return trace type, input, filters, candidates, final evidence, output, citation validation, metrics, and errors.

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
