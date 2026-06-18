# Implementation Roadmap

## Goal

Build the project in phases so each milestone produces testable software and a demoable capability.

## Phase 1: Project Foundation

Outcome:

- Monorepo structure exists.
- Backend and frontend services run locally against a hosted Supabase database.
- Environment configuration is documented.

Deliverables:

- FastAPI backend skeleton.
- Next.js frontend skeleton.
- Docker Compose for frontend and backend app services.
- Shared environment variables for Supabase runtime, migrations, SEC user agent, and OpenAI-compatible model provider.
- Alembic bootstrap for the initial schema.
- Basic health checks.

Acceptance criteria:

- `docker compose up` starts the local app services.
- Backend health endpoint returns healthy.
- Frontend loads the analyst workspace shell.
- Database connection is verified against Supabase.

## Phase 2: SEC Ingestion

Outcome:

- The worker ingests SEC filings and CompanyFacts metrics for the initial company set.

Deliverables:

- Ticker-to-CIK resolution.
- Company submissions fetch.
- Filing filter for 10-K, 10-Q, and selected 8-K.
- Filing download.
- CompanyFacts download.
- Ingestion job lifecycle.

Acceptance criteria:

- At least one company can be ingested end to end.
- Ingestion status shows document and metric counts.
- Failed documents do not fail the entire job when other documents succeed.

## Phase 3: Database And Indexing

Outcome:

- Documents, chunks, embeddings, metrics, jobs, and traces persist in Supabase Postgres.

Deliverables:

- Database schema.
- Section-aware parser.
- Chunker.
- Embedding adapter.
- pgvector storage.
- PostgreSQL full-text indexes.

Acceptance criteria:

- Chunks include citation metadata.
- Embeddings are stored for chunks.
- Full-text search can find exact filing terms.
- Re-ingestion is idempotent.

## Phase 4: Hybrid Retrieval

Outcome:

- The backend retrieves relevant evidence using filters, vector search, keyword search, and reranking.

Deliverables:

- Retrieval service.
- Metadata filters.
- Keyword retrieval.
- Vector retrieval.
- Score normalization.
- Reranker.
- Retrieval trace storage.

Acceptance criteria:

- Retrieval returns chunks filtered by ticker and filing type.
- Comparison queries can retrieve evidence for multiple companies.
- Traces show keyword candidates, vector candidates, reranked candidates, and final evidence.

## Phase 5: Grounded Chat

Outcome:

- The user can ask cited research questions.

Deliverables:

- OpenAI-compatible LLM adapter.
- Prompt assembly.
- Structured answer schema.
- Citation validation.
- Insufficient-evidence behavior.
- `POST /api/chat`.

Acceptance criteria:

- Answerable questions return citations.
- Unsupported questions return insufficient-evidence responses.
- Invalid citation ids are rejected or regenerated.
- Chat traces are stored.

## Phase 6: Reports

Outcome:

- The system generates cited analyst reports.

Deliverables:

- Company brief workflow.
- Risk summary workflow.
- Year over year risk change workflow.
- Multi-company comparison workflow.
- Report storage.
- Markdown export.

Acceptance criteria:

- Every report section has citations or an insufficient-evidence marker.
- Comparison reports preserve company-specific evidence.
- Reports link to traces.

## Phase 7: Frontend Workspace

Outcome:

- The user can operate the product through a polished full-stack UI.

Deliverables:

- Company index.
- Ingestion status view.
- Research chat.
- Citation drawer.
- Report generator.
- Comparison workspace.
- Trace inspector.

Acceptance criteria:

- The UI supports the main analyst workflows.
- Citations are inspectable without leaving the answer.
- Ingestion status and coverage are visible.

## Phase 8: Evaluation Dashboard

Outcome:

- The project demonstrates measurable RAG quality.

Deliverables:

- Benchmark question seed data.
- Evaluation runner.
- Retrieval metrics.
- Answer metrics.
- Evaluation dashboard.

Acceptance criteria:

- At least one 40 to 60 question benchmark run is stored.
- Dashboard shows aggregate and per-question results.
- Failed questions link to traces.

## Phase 9: Dockerized Demo And README

Outcome:

- The project is easy to run and explain.

Deliverables:

- Final Docker Compose setup.
- README.
- Architecture diagram.
- Demo script.
- Resume bullets.
- Known limitations.

Acceptance criteria:

- A reviewer can run the local demo from documented commands.
- README explains data sources, retrieval, citations, evaluation, and limitations.
- Demo script covers chat, citations, reports, and evaluation dashboard.

## Roadmap Acceptance Criteria

- Each phase has a concrete outcome.
- Each phase can be tested independently.
- The build order avoids frontend dependence on unavailable backend capabilities.
- The roadmap can be converted into a task-by-task implementation plan.

## Requirement Traceability

| Roadmap phase | Design docs satisfied |
| --- | --- |
| Phase 1: Project Foundation | `02-system-architecture.md`, `12-backend-service-design.md`, `15-test-strategy.md` |
| Phase 2: SEC Ingestion | `03-data-ingestion-design.md`, `11-database-schema-design.md` |
| Phase 3: Database And Indexing | `03-data-ingestion-design.md`, `04-rag-retrieval-design.md`, `11-database-schema-design.md` |
| Phase 4: Hybrid Retrieval | `04-rag-retrieval-design.md`, `08-evaluation-and-observability.md` |
| Phase 5: Grounded Chat | `04-rag-retrieval-design.md`, `06-api-and-data-model.md`, `13-llm-provider-design.md` |
| Phase 6: Reports | `05-agent-and-report-workflows.md`, `06-api-and-data-model.md` |
| Phase 7: Frontend Workspace | `07-frontend-ux-design.md`, `06-api-and-data-model.md` |
| Phase 8: Evaluation Dashboard | `08-evaluation-and-observability.md`, `15-test-strategy.md` |
| Phase 9: Dockerized Demo And README | `10-demo-and-resume-guide.md`, `14-security-and-data-governance.md` |

## Vertical Slice Definition

Before building every feature, create a vertical slice:

1. One seeded company record.
2. One ingestion job path using mock SEC fixture data.
3. One parsed document with chunks.
4. One deterministic embedding path.
5. One retrieval query.
6. One mock grounded answer with citations.
7. One frontend page showing answer and citation details.

This slice proves interfaces before the project expands to the full company set and real provider calls.

## Milestone Exit Rules

Each phase exits only when:

- Tests for that phase pass.
- Docs affected by that phase remain accurate.
- Demo path still works for completed capabilities.
- Any intentionally deferred requirement is listed in the phase notes.
