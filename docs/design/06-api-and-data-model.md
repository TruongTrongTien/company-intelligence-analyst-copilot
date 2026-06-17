# API And Data Model

## Goal

The API and data model support ingestion, company discovery, cited chat, report generation, evaluation, and trace inspection.

## API Conventions

- JSON request and response bodies.
- ISO 8601 timestamps.
- UUID ids for internal records.
- Tickers are uppercase.
- Errors return a machine-readable `code` and human-readable `message`.

## Endpoints

### `GET /api/health`

Returns backend health and dependency readiness.

Response:

```json
{
  "status": "healthy",
  "database": "ready",
  "version": "local"
}
```

### `GET /api/companies`

Returns indexed companies and coverage.

Response fields:

- `ticker`
- `name`
- `cik`
- `document_count`
- `chunk_count`
- `metric_count`
- `latest_filing_date`
- `ingestion_status`

### `POST /api/ingest/company`

Creates an ingestion job.

Request:

```json
{
  "ticker": "NVDA",
  "filing_types": ["10-K", "10-Q", "8-K"],
  "start_date": "2023-01-01",
  "end_date": "2026-06-16"
}
```

Response:

```json
{
  "job_id": "uuid",
  "status": "queued"
}
```

### `GET /api/ingest/jobs/{job_id}`

Returns ingestion job status, counts, and errors.

### `POST /api/chat`

Runs grounded research chat.

Request:

```json
{
  "question": "What are NVIDIA's main risks from the latest 10-K?",
  "tickers": ["NVDA"],
  "filters": {
    "filing_types": ["10-K"],
    "sections": ["Risk Factors"]
  }
}
```

Response:

```json
{
  "answer_type": "grounded_answer",
  "answer": "NVIDIA describes risks related to supply constraints, demand volatility, competition, and regulatory limits on advanced chips.",
  "citations": [
    {
      "citation_id": "C1",
      "chunk_id": "uuid",
      "ticker": "NVDA",
      "company_name": "NVIDIA Corporation",
      "filing_type": "10-K",
      "filing_date": "2025-02-26",
      "section": "Risk Factors",
      "source_url": "https://www.sec.gov/...",
      "excerpt": "..."
    }
  ],
  "trace_id": "uuid"
}
```

### `POST /api/reports/company-brief`

Generates a cited company brief.

Request fields:

- `ticker`
- `start_date`
- `end_date`
- `focus_areas`

### `POST /api/reports/risk-summary`

Generates a risk summary for one company.

Request fields:

- `ticker`
- `filing_preference`

### `POST /api/reports/risk-change`

Compares risk-factor sections across two annual filings.

Request fields:

- `ticker`
- `base_filing_year`
- `comparison_filing_year`

### `POST /api/reports/compare`

Generates a multi-company comparison memo.

Request fields:

- `tickers`
- `dimensions`
- `start_date`
- `end_date`

### `POST /api/evals/run`

Runs a benchmark evaluation.

Request fields:

- `benchmark_id`
- `retrieval_config`
- `model_config`

### `GET /api/evals/runs`

Lists evaluation runs with aggregate metrics.

### `GET /api/traces/{trace_id}`

Returns retrieval and generation trace details for debugging.

Task 5 exposes chat traces with combined `candidates`, empty `vector_candidates`, deterministic `output`, and citation-id validation details. The database model stores `Document.form_type`; API payloads expose this as `filing_type`.

## Core Entities

### Company

| Field | Description |
| --- | --- |
| `id` | Internal company id. |
| `ticker` | Stock ticker. |
| `name` | Company name. |
| `cik` | SEC CIK. |
| `exchange` | Exchange when available. |
| `created_at` | Record creation timestamp. |

### Document

| Field | Description |
| --- | --- |
| `id` | Internal document id. |
| `company_id` | Linked company. |
| `accession_number` | SEC accession number. |
| `form_type` | 10-K, 10-Q, or 8-K. |
| `filing_date` | SEC filing date. |
| `period_end_date` | Period end date. |
| `source_url` | SEC source URL. |
| `title` | Display title. |
| `text_hash` | Idempotency hash. |
| `parse_status` | succeeded, partial, or failed. |

### DocumentChunk

| Field | Description |
| --- | --- |
| `id` | Internal chunk id. |
| `document_id` | Linked document. |
| `company_id` | Linked company. |
| `chunk_index` | Order inside document. |
| `section` | Filing section. |
| `text` | Chunk text. |
| `token_count` | Estimated token count. |
| `embedding` | pgvector embedding. |
| `source_url` | SEC source URL. |

### FinancialMetric

| Field | Description |
| --- | --- |
| `id` | Internal metric id. |
| `company_id` | Linked company. |
| `taxonomy` | SEC taxonomy. |
| `concept` | Metric concept. |
| `label` | Human label. |
| `unit` | Unit such as USD or shares. |
| `value` | Numeric value. |
| `fiscal_year` | Fiscal year. |
| `fiscal_period` | Fiscal period. |
| `form_type` | Source filing form. |
| `filed_date` | Filed date. |

### IngestionJob

Stores ticker, requested filters, lifecycle state, counts, errors, and timestamps.

### ChatSession And ChatMessage

Store conversation metadata, user questions, assistant answers, selected tickers, citations, and trace ids.

### RetrievalTrace

Stores query, filters, candidate chunks, scores, final evidence, prompt metadata, answer, citations, latency, cost estimate, and errors.

### Citation

Stores citation id, chunk id, report or message id, source metadata, excerpt, and display order.

### GeneratedReport

Stores report type, inputs, generated Markdown, structured sections, citations, trace id, and model configuration.

### EvaluationQuestion

Stores benchmark question, expected evidence hints, companies, category, and accepted source constraints.

### EvaluationRun

Stores run configuration, per-question results, aggregate metrics, latency, estimated cost, and timestamps.

## API And Data Model Acceptance Criteria

- All major product workflows have an endpoint.
- Chat and report responses include citations and trace ids.
- Document chunks preserve source metadata needed for citations.
- Financial metrics are modeled separately from document chunks.
- Evaluation runs are stored with both aggregate and per-question results.

## Shared Enum Values

### Filing Types

- `10-K`
- `10-Q`
- `8-K`

### Ingestion Job Status

- `queued`
- `running`
- `succeeded`
- `partial`
- `failed`

### Answer Types

- `grounded_answer`
- `partial_answer`
- `insufficient_evidence`

### Report Types

- `company_brief`
- `risk_summary`
- `risk_change`
- `comparison_memo`

### Report Status

- `created`
- `retrieving`
- `drafting`
- `validating`
- `succeeded`
- `partial`
- `failed`

## Standard Error Response

All endpoints should return this shape for expected errors:

Implementation note: the current FastAPI service error handler returns expected service errors under a top-level `detail` object. The `error` shape below is the target API design.

```json
{
  "error": {
    "code": "validation_error",
    "message": "Unsupported filing type.",
    "details": {
      "field": "filing_types",
      "allowed_values": ["10-K", "10-Q", "8-K"]
    }
  }
}
```

Allowed error codes:

- `validation_error`
- `not_found`
- `conflict`
- `upstream_error`
- `rate_limited`
- `internal_error`

## Detailed Response Contracts

### Company Coverage Response

Each company item should include:

```json
{
  "ticker": "NVDA",
  "name": "NVIDIA Corporation",
  "cik": "0001045810",
  "document_count": 12,
  "chunk_count": 842,
  "metric_count": 390,
  "latest_filing_date": "2025-02-26",
  "last_successful_ingestion_at": "2026-06-16T09:00:00Z",
  "ingestion_status": "succeeded"
}
```

### Ingestion Job Response

Each job response should include:

```json
{
  "job_id": "uuid",
  "ticker": "NVDA",
  "status": "partial",
  "documents_fetched": 8,
  "documents_parsed": 7,
  "chunks_indexed": 512,
  "metrics_stored": 390,
  "errors": [
    {
      "stage": "parse",
      "severity": "warning",
      "message": "One 8-K filing had limited extractable text.",
      "retryable": false
    }
  ]
}
```

### Chat Response

Task 5 chat responses include:

```json
{
  "answer_type": "grounded_answer",
  "answer": "NVIDIA describes risks related to supply constraints, demand volatility, competition, and regulatory limits on advanced chips.",
  "citations": [
    {
      "citation_id": "C1",
      "chunk_id": "uuid",
      "ticker": "NVDA",
      "company_name": "NVIDIA Corporation",
      "filing_type": "10-K",
      "filing_date": "2025-02-26",
      "section": "Risk Factors",
      "source_url": "https://www.sec.gov/...",
      "excerpt": "We depend on third parties for manufacturing..."
    }
  ],
  "trace_id": "uuid"
}
```

Unsupported vertical-slice questions return `answer_type: insufficient_evidence`, an explanatory answer, no citations, and a trace id.

### Trace Response

Task 5 trace responses include:

```json
{
  "id": "uuid",
  "trace_type": "chat",
  "input": {},
  "filters": {},
  "candidates": [],
  "keyword_candidates": [],
  "vector_candidates": [],
  "reranked_candidates": [],
  "final_evidence": [],
  "model_calls": [],
  "output": {},
  "citation_validation": {
    "valid": true,
    "invalid_ids": []
  },
  "metrics": {},
  "errors": [],
  "chat_session_id": null,
  "created_at": "2026-06-17T00:00:00"
}
```

### Report Response

Report endpoints should return:

```json
{
  "report_id": "uuid",
  "report_type": "company_brief",
  "status": "succeeded",
  "markdown": "# Company Brief: NVIDIA\n\n...",
  "sections": [],
  "citations": [],
  "trace_id": "uuid"
}
```

## Pagination Rules

List endpoints should support:

- `limit`: default 50, maximum 100.
- `offset`: default 0.
- Stable sort by creation time descending unless a view requires a different order.

Version 1 list endpoints are `GET /api/companies`, `GET /api/evals/runs`, and future report history endpoints.
