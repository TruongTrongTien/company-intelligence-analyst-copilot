# Backend Service Design

## Goal

The backend exposes typed APIs, runs ingestion and RAG services, persists traces, and coordinates bounded analyst workflows. FastAPI routes should stay thin. Business logic belongs in services and repositories.

## Backend Package Layout

Use this logical package structure:

| Package | Responsibility |
| --- | --- |
| `app.api` | FastAPI route modules and dependency wiring. |
| `app.core` | Settings, logging, errors, and shared constants. |
| `app.db` | SQLAlchemy engine, sessions, models, migrations, repositories. |
| `app.ingestion` | SEC client, parser, chunker, ingestion job orchestration. |
| `app.rag` | Retrieval, reranking, evidence packs, citation validation. |
| `app.llm` | OpenAI-compatible LLM and embedding adapters. |
| `app.reports` | Company brief, risk summary, risk-change, comparison workflows. |
| `app.evals` | Benchmark loading, evaluation runner, metric calculators. |
| `app.traces` | Trace creation, persistence, and lookup. |
| `app.worker` | Worker entrypoint and job execution loop. |
| `tests` | Unit, integration, contract, and evaluation tests. |

## Route Modules

| Route module | Endpoints |
| --- | --- |
| `health` | `GET /api/health` |
| `companies` | `GET /api/companies` |
| `ingestion` | `POST /api/ingest/company`, `GET /api/ingest/jobs/{job_id}` |
| `chat` | `POST /api/chat` |
| `reports` | Report generation endpoints |
| `evaluations` | Evaluation run endpoints |
| `traces` | `GET /api/traces/{trace_id}` |

Routes should:

- Validate request schemas.
- Call one service method.
- Map service results to response schemas.
- Convert expected service errors to standard error responses.

Routes should not:

- Query SEC directly.
- Build prompts.
- Run retrieval algorithms.
- Write database rows directly except through repositories.

## Service Interfaces

### Ingestion Service

Responsibilities:

- Create ingestion jobs.
- Resolve ticker and CIK.
- Fetch SEC submissions and filings.
- Parse and chunk documents.
- Fetch and normalize CompanyFacts.
- Update job counts and errors.

Primary methods:

- `create_company_job(request)`
- `run_job(job_id)`
- `get_job(job_id)`

### RAG Service

Responsibilities:

- Validate retrieval filters.
- Run hybrid retrieval.
- Rerank candidates.
- Build evidence pack.
- Generate answer.
- Validate citations.
- Store retrieval trace.

Primary methods:

- `answer_question(request)`
- `retrieve_evidence(request)`
- `validate_citations(answer, evidence_pack)`

### Report Service

Responsibilities:

- Run fixed analyst workflows.
- Create retrieval tasks.
- Generate section outputs.
- Validate section citations.
- Store reports and citations.

Primary methods:

- `generate_company_brief(request)`
- `generate_risk_summary(request)`
- `generate_risk_change(request)`
- `generate_comparison_memo(request)`

### Evaluation Service

Responsibilities:

- Load benchmark questions.
- Run questions through RAG service.
- Calculate metrics.
- Store run and result rows.

Primary methods:

- `run_benchmark(request)`
- `list_runs()`
- `get_run(run_id)`

## Repository Boundaries

Repositories should provide narrow persistence methods:

- `CompanyRepository`
- `DocumentRepository`
- `ChunkRepository`
- `MetricRepository`
- `IngestionJobRepository`
- `TraceRepository`
- `ReportRepository`
- `EvaluationRepository`

Repositories return domain objects or typed records. They do not call LLMs, SEC, or other repositories unless a transaction requires it.

## Worker Responsibilities

The worker process:

- Polls queued ingestion jobs.
- Marks jobs running.
- Calls ingestion service.
- Commits progress after each document or metric batch.
- Marks jobs succeeded, partial, or failed.

Version 1 can use database-backed polling. A dedicated queue such as Redis or Celery is deferred until needed.

## Configuration

Required settings:

| Setting | Purpose |
| --- | --- |
| `DATABASE_URL` | PostgreSQL connection string. |
| `SEC_USER_AGENT` | Required SEC user agent string. |
| `LLM_BASE_URL` | OpenAI-compatible API base URL. |
| `LLM_API_KEY` | Model provider key. |
| `CHAT_MODEL` | Chat model name. |
| `EMBEDDING_MODEL` | Embedding model name. |
| `USE_MOCK_PROVIDERS` | Enables deterministic providers for tests. |

## Error Handling

Service errors should map to standard API errors:

| Service condition | Error code |
| --- | --- |
| Invalid request | `validation_error` |
| Missing company, job, report, or trace | `not_found` |
| Duplicate active job | `conflict` |
| SEC or model provider failure | `upstream_error` |
| Provider throttling | `rate_limited` |
| Unexpected failure | `internal_error` |

## Backend Acceptance Criteria

- Each endpoint delegates to a service.
- Each service is testable without running the frontend.
- Tests can use deterministic mock LLM and embedding providers.
- Worker and backend reuse ingestion service code.
- All generated outputs can be traced.
