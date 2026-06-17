# Technical Documentation

Company Intelligence Analyst Copilot is a backend-first analyst research project. The current repository proves ingestion, persistence, and API contracts for a deterministic SEC-fixture vertical slice. The full analyst workspace, cited RAG flows, and metrics coverage are still in design or planned implementation.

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

The current codebase has a FastAPI backend, SQLAlchemy persistence models, repository tests, and a deterministic NVDA fixture ingestion API. The frontend is scaffolded but not yet a full analyst workspace.

Implemented now:

- `GET /api/health`
- `POST /api/ingest/company`
- `GET /api/ingest/jobs/{job_id}`
- SQLAlchemy models for companies, documents, chunks, ingestion jobs, traces, chat sessions, chat messages, and citations
- Deterministic fixture parsing and chunking for one NVIDIA 10-K excerpt
- Backend tests for health, repositories, models, and fixture ingestion

Designed but not implemented yet:

- `GET /api/companies`
- `POST /api/chat`
- `GET /api/traces/{trace_id}`
- Real SEC ingestion
- Embeddings and pgvector retrieval
- RAG answer generation
- Report workflows
- Evaluation dashboard
- Dockerized backend and frontend services

## Source Of Truth

These docs describe the current code and the target design. When a feature is not implemented, the page says so explicitly.

Use these source files to verify behavior:

- Backend app: `apps/backend/app/main.py`
- API schemas: `apps/backend/app/api/schemas.py`
- Ingestion route: `apps/backend/app/api/ingestion.py`
- Ingestion service: `apps/backend/app/ingestion/service.py`
- Database models: `apps/backend/app/db/models.py`
- Repository tests: `apps/backend/tests/test_models_and_repositories.py`
- Ingestion contract tests: `apps/backend/tests/test_ingestion_contract.py`
