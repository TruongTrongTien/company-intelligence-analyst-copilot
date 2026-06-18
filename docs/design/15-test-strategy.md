# Test Strategy

Important: this page defines the target test strategy for the full product. For tests that exist in the current repo, use `docs/technical/implementation-status.md` and `docs/technical/local-development.md`.

## Goal

The test strategy proves that ingestion, retrieval, generation, reports, evaluation, and frontend workflows work without relying on live model calls or unstable network access during normal test runs.

## Test Pyramid

| Layer | Purpose |
| --- | --- |
| Unit tests | Validate pure logic such as parsing, chunking, score fusion, citation validation, metric calculation. |
| Service tests | Validate backend services with test database and mock providers. |
| API contract tests | Validate request and response schemas for public endpoints. |
| Integration tests | Validate Alembic migrations, Supabase/Postgres compatibility, pgvector availability, and worker job lifecycle. |
| Frontend tests | Validate rendering, states, and API response handling. |
| Evaluation tests | Validate benchmark execution and metric calculation. |
| Demo checks | Validate local Docker Compose workflow. |

## Required Test Doubles

Use deterministic mocks for:

- SEC submissions responses.
- SEC filing documents.
- CompanyFacts responses.
- Chat model provider.
- Embedding provider.
- Optional reranker provider.

Network-dependent tests should be marked separately and excluded from default test runs.

## Backend Unit Tests

Required coverage:

- Ticker normalization.
- Filing type validation.
- SEC accession idempotency keys.
- Filing selection rules.
- Section extraction from fixture filings.
- Chunk boundaries and metadata.
- CompanyFacts normalization.
- Score fusion.
- Evidence-pack construction.
- Citation id validation.
- Insufficient-evidence decision rules.
- Report section status calculation.
- Evaluation metric calculation.

## Backend Service Tests

Required scenarios:

- Create ingestion job for a supported ticker.
- Reject unsupported filing type.
- Run ingestion from fixture data.
- Mark ingestion partial when one document parse fails.
- Store chunks with citation metadata.
- Retrieve chunks by ticker, filing type, date, and section.
- Generate a grounded mock answer with valid citations.
- Return insufficient evidence when retrieval has no usable chunks.
- Generate a company brief with section statuses.
- Generate a comparison memo that preserves company evidence.
- Store traces for chat, reports, and evaluation.

## API Contract Tests

Test these endpoints:

- `GET /api/health`
- `GET /api/companies`
- `POST /api/ingest/company`
- `GET /api/ingest/jobs/{job_id}`
- `POST /api/chat`
- `POST /api/reports/company-brief`
- `POST /api/reports/risk-summary`
- `POST /api/reports/risk-change`
- `POST /api/reports/compare`
- `POST /api/evals/run`
- `GET /api/evals/runs`
- `GET /api/traces/{trace_id}`

Each contract test should check:

- Success response shape.
- Validation error shape.
- Required trace id when generation occurs.
- Citation shape when citations exist.

## Frontend Tests

Required scenarios:

- Company index renders company coverage.
- Ingestion status shows queued, running, succeeded, partial, and failed states.
- Research chat displays grounded answers.
- Research chat displays insufficient-evidence responses.
- Citation drawer opens and shows metadata.
- Report generator renders Markdown and citations.
- Comparison workspace shows company-specific evidence.
- Evaluation dashboard shows run summary and per-question results.
- Trace inspector shows retrieval stages.

## Evaluation Tests

Required scenarios:

- Benchmark seed data loads.
- Evaluation run creates one result per question.
- Retrieval hit rate is calculated correctly.
- Citation validity fails when a citation id is absent from evidence.
- Insufficient-evidence correctness is calculated for unsupported questions.
- Failed questions do not stop the full run.

## Demo Verification

Before a portfolio release, verify:

1. Docker Compose starts the local app services.
2. Backend health endpoint responds.
3. Frontend loads the analyst workspace.
4. One fixture or real SEC ingestion run completes.
5. One cited chat answer appears.
6. One report is generated.
7. One evaluation run appears in the dashboard.
8. One trace can be inspected.

## Test Acceptance Criteria

- Default tests run without real SEC or model-provider network calls.
- Integration tests verify database schema and pgvector setup.
- Contract tests cover all public endpoints.
- Evaluation tests cover retrieval, citation, and insufficient-evidence metrics.
- Frontend tests cover empty, loading, success, partial, and error states.
