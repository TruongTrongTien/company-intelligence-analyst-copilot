# Architecture

This page explains the architecture for implementers and maintainers. It separates the implemented vertical slice from the intended full system.

## System Purpose

Company Intelligence Analyst Copilot lets an analyst ask research questions about public companies and inspect the evidence behind each answer. The system is designed around SEC filings, financial metrics, cited RAG answers, retrieval traces, and bounded report workflows.

The current vertical slice proves ingestion, persistence, company coverage, deterministic retrieval, cited chat, and trace lookup. Later tasks add the frontend analyst workspace, live SEC ingestion, vector retrieval, and real model-backed generation.

## Current Runtime Shape

```mermaid
flowchart LR
    Client["HTTP client or test client"] --> API["FastAPI app"]
    API --> Routes["API routes"]
    Routes --> Service["IngestionService"]
    Routes --> Chat["ChatService"]
    Routes --> Trace["TraceService"]
    Service --> Parser["Fixture parser"]
    Service --> Chunker["Fixture chunker"]
    Service --> Repos["Repositories"]
    Chat --> Repos
    Trace --> Repos
    Repos --> DB[("SQLAlchemy over Supabase Postgres")]
```

Implemented files:

| Layer | Files | Responsibility |
| --- | --- | --- |
| App factory | `apps/backend/app/main.py` | Creates FastAPI app, registers health route, includes API routers, maps `ServiceError` to JSON errors. |
| API routes | `apps/backend/app/api/companies.py`, `apps/backend/app/api/ingestion.py`, `apps/backend/app/api/chat.py`, `apps/backend/app/api/traces.py` | Validates HTTP requests, maps repository or service results to response schemas, and commits API work. |
| API schemas | `apps/backend/app/api/schemas.py` | Defines Pydantic request and response models. |
| Services | `apps/backend/app/ingestion/service.py`, `apps/backend/app/rag/service.py`, `apps/backend/app/traces/service.py` | Coordinates fixture ingestion, deterministic chat answers, citation validation, and trace lookup. |
| Parsing | `apps/backend/app/ingestion/parser.py` | Splits fixture text into filing sections. |
| Chunking | `apps/backend/app/ingestion/chunker.py` | Converts parsed sections into deterministic chunks. |
| Persistence | `apps/backend/app/db/models.py`, `apps/backend/app/db/repositories.py`, `apps/backend/alembic` | Defines SQLAlchemy models, narrow repository methods, and Alembic migrations. |
| Tests | `apps/backend/tests` | Verifies contracts, repositories, fixture ingestion, and SQLite behavior. |

## Target Architecture

```mermaid
flowchart LR
    Analyst["Analyst workspace"] --> Frontend["Next.js App Router"]
    Frontend --> Backend["FastAPI backend"]
    Backend --> DB[("Supabase Postgres + pgvector")]
    Backend --> Ingestion["Ingestion service"]
    Backend --> RAG["RAG service"]
    Backend --> Reports["Report workflows"]
    Backend --> Traces["Trace service"]
    Ingestion --> SEC["SEC filings and CompanyFacts"]
    Ingestion --> Parser["Parser and chunker"]
    Parser --> DB
    RAG --> Retrieval["Keyword + vector retrieval"]
    Retrieval --> DB
    RAG --> LLM["OpenAI-compatible model provider"]
    RAG --> Traces
    Reports --> RAG
```

The target system keeps long-running ingestion, retrieval, generation, trace storage, and UI rendering separate. This makes each part testable without running the full stack.

## Backend Module Boundaries

| Module | Owns | Must not own |
| --- | --- | --- |
| `app.api` | Request schemas, route wiring, dependency injection, response mapping. | Parsing, retrieval algorithms, prompt construction, SEC calls. |
| `app.core` | Settings, application errors, shared constants. | Product workflows. |
| `app.db` | SQLAlchemy engine, sessions, models, repositories. | Business decisions, external API calls, prompt logic. |
| `app.ingestion` | Filing selection, fixture ingestion, parsing, chunk preparation, job orchestration. | Chat answers, UI state, report formatting. |
| `app.rag` | Retrieval, evidence packs, answer generation, citation validation. | HTTP route details, frontend components. |
| `app.traces` | Trace creation and lookup. | Retrieval scoring policy. |

## Request Flow: Fixture Ingestion

1. A client sends `POST /api/ingest/company`.
2. FastAPI validates the body with `IngestCompanyRequest`.
3. The route creates `IngestionService` with a SQLAlchemy `Session`.
4. The service uppercases ticker and filing types.
5. The service returns a `validation_error` job when the request is outside the supported fixture scope.
6. For a matching `NVDA` 10-K request, the service creates a running job.
7. The service upserts `NVIDIA Corporation`.
8. The service upserts one `10-K` document with accession `0001045810-25-000023`.
9. The parser splits fixture text into sections.
10. The chunker creates three deterministic chunks.
11. The service replaces document chunks and marks each chunk with `embedding_status: pending`.
12. The service marks the job `succeeded` with document and chunk counts.
13. The API route commits, refreshes the job, and returns `IngestionJobResponse`.

## Trust Boundaries

| Boundary | Rule |
| --- | --- |
| User input | Treat request bodies as untrusted. Validate through Pydantic and service rules. |
| LLM output | Treat generated answers as untrusted until citations are validated. Task 5 validates deterministic citation ids; full LLM output validation is still future work. |
| SEC data | Treat SEC filings as the authoritative source for the project scope. Live SEC ingestion is not implemented yet. |
| Database state | Use repositories for persistence writes when business logic needs stable behavior. |
| Test fixtures | Fixture data is deterministic demo data. It should not be treated as live SEC coverage. |

## Current Limitations

- The current backend does not create database tables at application startup. Run Alembic before using ingestion against a persistent database.
- `docker-compose.yml` now starts app services only. Supabase remains an external dependency supplied through environment variables.
- The fixture asset lives under `apps/backend/tests/fixtures` because Task 3 specifies that path.
- `DocumentChunk.embedding_status` defaults to `succeeded` in the model/repository path when the caller does not set it. Fixture ingestion sets it to `pending` explicitly.
- Deterministic RAG, chat, and trace lookup are implemented for the fixture slice. Frontend workflows and full hybrid/vector retrieval remain planned.
