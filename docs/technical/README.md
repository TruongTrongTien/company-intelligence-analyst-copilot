# Technical Documentation

Company Intelligence Analyst Copilot is a backend-first analyst research project. The current repository proves ingestion, persistence, and API contracts for a deterministic SEC-fixture vertical slice. Persistent runtime data now targets hosted Supabase Postgres, while fast local tests continue to use in-memory SQLite.

This documentation is split by reader task. Use these pages when you need to understand, extend, verify, or operate the project.

## Documentation Map

| Page | Use it for |
| --- | --- |
| [Architecture](architecture.md) | Understand the current implementation, target system, module boundaries, and request flows. |
| [API Reference](api-reference.md) | See implemented endpoints, request bodies, response bodies, errors, and examples. |
| [Data Model](data-model.md) | Understand persisted entities, relationships, repository behavior, and schema constraints. |
| [Fixture Ingestion](fixture-ingestion.md) | Run and extend the deterministic NVDA ingestion path. |
| [RAG Methodology](rag-methodology.md) | Understand retrieval, evidence packs, citation validation, traces, and insufficient-evidence policy. |
| [Local Development](local-development.md) | Set up the repo, run tests, and start local services. |
| [Implementation Status](implementation-status.md) | Check what is implemented now, what is designed, and what is deferred. |

## Current Implementation Boundary

The current codebase has a FastAPI backend, SQLAlchemy persistence models, Alembic migrations, repository tests, deterministic NVDA fixture ingestion, deterministic cited chat, trace lookup, and a compact Next.js analyst workspace for companies, research, and trace inspection.

Implemented now:

- `GET /api/companies`
- `GET /api/health`
- `POST /api/ingest/company`
- `GET /api/ingest/jobs/{job_id}`
- `POST /api/chat`
- `GET /api/traces/{trace_id}`
- Alembic bootstrap for the current SQLAlchemy schema
- SQLAlchemy models for companies, documents, chunks, ingestion jobs, traces, chat sessions, chat messages, and citations
- Deterministic fixture parsing and chunking for one NVIDIA 10-K excerpt
- Deterministic keyword-overlap retrieval, citation-id validation, and trace-backed chat responses
- Backend tests for company coverage, health, repositories, models, fixture ingestion, RAG, chat, and traces
- Frontend routes for `/companies`, `/research`, `/traces`, and `/traces/[traceId]`
- Frontend components for company coverage, cited research answers, citation inspection, and trace details
- Frontend component tests and TypeScript verification

Designed but not implemented yet:

- Real SEC ingestion
- Embeddings and pgvector retrieval
- Real LLM-backed RAG answer generation
- Report workflows
- Evaluation dashboard
- Production-ready Supabase automation beyond manual env configuration

## Source Of Truth

These docs describe the current code and the target design. When a feature is not implemented, the page says so explicitly.

Use these source files to verify behavior:

- Backend app: `apps/backend/app/main.py`
- Companies route: `apps/backend/app/api/companies.py`
- API schemas: `apps/backend/app/api/schemas.py`
- Chat route: `apps/backend/app/api/chat.py`
- Ingestion route: `apps/backend/app/api/ingestion.py`
- Trace route: `apps/backend/app/api/traces.py`
- Ingestion service: `apps/backend/app/ingestion/service.py`
- RAG service: `apps/backend/app/rag/service.py`
- Database models: `apps/backend/app/db/models.py`
- Repository tests: `apps/backend/tests/test_models_and_repositories.py`
- Companies contract tests: `apps/backend/tests/test_companies_contract.py`
- Ingestion contract tests: `apps/backend/tests/test_ingestion_contract.py`
- Chat contract tests: `apps/backend/tests/test_chat_contract.py`
- Trace contract tests: `apps/backend/tests/test_trace_contract.py`
