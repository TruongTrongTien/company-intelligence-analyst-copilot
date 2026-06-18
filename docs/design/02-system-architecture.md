# System Architecture

## Architecture Goal

The system separates product UI, API orchestration, ingestion, retrieval, generation, evaluation, and persistence. Each component has one clear responsibility so the project is easy to explain, test, and extend.

## High-Level Diagram

```mermaid
flowchart LR
    U["Analyst user"] --> FE["Next.js analyst workspace"]
    FE --> API["FastAPI backend"]

    API --> DB[("Supabase Postgres + pgvector")]
    API --> RAG["RAG service"]
    API --> REP["Report workflow service"]
    API --> EVAL["Evaluation service"]

    WORKER["Ingestion worker"] --> SEC["SEC EDGAR + CompanyFacts"]
    WORKER --> PARSE["Document parser"]
    PARSE --> CHUNK["Section-aware chunker"]
    CHUNK --> EMB["Embedding adapter"]
    EMB --> DB
    WORKER --> DB

    RAG --> RET["Hybrid retrieval"]
    RET --> DB
    RAG --> RERANK["Reranker"]
    RAG --> LLM["OpenAI-compatible LLM adapter"]
    REP --> RAG
    EVAL --> RAG

    API --> TRACE["Trace logger"]
    RAG --> TRACE
    REP --> TRACE
    EVAL --> TRACE
    TRACE --> DB
```

## Component Responsibilities

| Component | Responsibility |
| --- | --- |
| Next.js analyst workspace | Provides company index, research chat, citation drawer, report generator, comparison workspace, and evaluation dashboard. |
| FastAPI backend | Exposes APIs, validates requests, coordinates services, and returns typed responses. |
| Ingestion worker | Runs long-running SEC ingestion and indexing jobs outside request-response paths. |
| SEC client | Resolves tickers, fetches company submissions, downloads filings, and retrieves CompanyFacts metrics. |
| Document parser | Converts filings into normalized text and section metadata. |
| Chunker | Creates section-aware chunks with stable metadata and source offsets. |
| Embedding adapter | Generates embeddings through an OpenAI-compatible embedding provider. |
| Supabase Postgres + pgvector | Stores app data, documents, chunks, metrics, vectors, full-text indexes, traces, reports, and eval results. |
| RAG service | Performs filtering, hybrid retrieval, reranking, prompt assembly, answer generation, and citation validation. |
| Report workflow service | Runs bounded analyst workflows that call retrieval and generation steps in fixed order. |
| Evaluation service | Runs benchmark questions and computes retrieval and answer-quality metrics. |
| Trace logger | Records inputs, retrieved chunks, scores, citations, model usage, latency, and errors. |

## Runtime Services

The local app runtime uses Docker Compose with these services:

| Service | Purpose |
| --- | --- |
| `frontend` | Next.js app. |
| `backend` | FastAPI app. |
| `worker` | SEC ingestion and indexing worker. |
| `supabase` | Hosted Postgres dependency supplied through environment configuration, not a local container. |

## Request Flow: Research Chat

1. The user selects tickers and asks a question in the frontend.
2. The frontend calls `POST /api/chat`.
3. The backend validates tickers, filters, and question length.
4. The RAG service retrieves candidate chunks with vector and keyword search.
5. The reranker orders candidates by question relevance.
6. The prompt assembler builds a compact evidence pack.
7. The LLM adapter generates a structured answer with citation references.
8. The citation validator verifies that cited chunk ids exist in the evidence pack.
9. The trace logger stores retrieval results, scores, answer, citations, latency, and cost estimate.
10. The backend returns answer, citations, and trace id.

## Request Flow: Ingestion

1. The user submits a ticker and document filters.
2. The backend creates an ingestion job.
3. The worker resolves ticker to CIK.
4. The worker fetches SEC submissions and selected filings.
5. The parser extracts text, sections, filing metadata, and source URLs.
6. The chunker creates section-aware chunks.
7. The embedding adapter embeds chunks.
8. The worker stores documents, chunks, vectors, and CompanyFacts metrics.
9. The job status is updated with counts and errors.

## Trust Boundaries

- SEC data is treated as the authoritative source for version 1.
- LLM output is treated as untrusted until citations are validated.
- User questions are untrusted input and must not be interpolated into SQL.
- Retrieved chunks are the only evidence allowed in generated answers and reports.
- Evaluation scores are diagnostic signals, not proof of financial correctness.

## Failure Handling

| Failure | Expected behavior |
| --- | --- |
| SEC request fails | Mark job as retryable, store error, and keep prior indexed data. |
| Filing parse fails | Mark document as failed and continue with other documents. |
| Embedding provider fails | Retry with backoff, then mark chunk indexing as failed. |
| Retrieval returns weak evidence | Return insufficient-evidence response. |
| LLM returns invalid citation ids | Regenerate once, then return insufficient-evidence response if still invalid. |
| Evaluation question fails | Mark the question failed and continue the run. |

## Architecture Acceptance Criteria

- Backend services can be tested without the frontend.
- Retrieval can be evaluated without report generation.
- Report workflows call the RAG service through explicit interfaces.
- No component depends on unrestricted web browsing.
- Traces are stored for chat, reports, and evaluations.

## Module Boundaries

Backend modules should follow these boundaries:

| Module | Owns | Must not own |
| --- | --- | --- |
| API routes | Request validation, response mapping, dependency injection. | SEC parsing, retrieval algorithms, prompt construction. |
| Ingestion services | SEC calls, filing selection, parsing, chunk preparation. | UI state, answer generation. |
| Repositories | Database reads and writes. | Business decisions and model prompts. |
| RAG services | Retrieval, reranking, evidence packs, citation validation. | HTTP route details and frontend display rules. |
| Report services | Fixed workflow orchestration and report persistence. | Open-ended browsing or arbitrary tool selection. |
| Evaluation services | Benchmark execution and metric calculation. | Product UI rendering. |
| Provider adapters | LLM and embedding API calls. | Retrieval policy and product-specific answer rules. |

Frontend modules should separate:

- API client functions.
- Page-level route components.
- Reusable UI components.
- Feature-specific panels.
- Type definitions shared across feature views.

## Deployment Topology

Local development uses one Docker Compose network:

| Container | Exposes | Depends on |
| --- | --- | --- |
| `supabase` | Managed external service | None |
| `backend` | `8000` | `supabase` |
| `worker` | No public port | `supabase` |
| `frontend` | `3000` | `backend` |

The worker and backend share the same code image but run different commands. The worker processes ingestion and indexing jobs. The backend serves HTTP requests. For the current repository snapshot, only frontend and backend Docker services are implemented; the worker remains planned work.

## Data Flow Contracts

The architecture relies on these contracts:

- Ingestion writes `Document`, `DocumentChunk`, and `FinancialMetric` records before retrieval can use them.
- Retrieval reads only indexed chunks with `embedding_status: succeeded`.
- Generation receives an evidence pack with stable citation ids.
- Citation validation rejects citation ids that are not in the evidence pack.
- Reports and evaluations store trace ids for later inspection.

## Error Model

All backend errors should map to one of these categories:

| Category | HTTP status | Example |
| --- | ---: | --- |
| `validation_error` | 422 | Invalid ticker list or unsupported filing type. |
| `not_found` | 404 | Unknown job id or trace id. |
| `conflict` | 409 | Duplicate active ingestion job for the same ticker. |
| `upstream_error` | 502 | SEC or model provider unavailable. |
| `rate_limited` | 429 | SEC or model provider throttled requests. |
| `internal_error` | 500 | Unexpected service failure. |

Errors returned to the frontend should include `code`, `message`, and optional `details`.
