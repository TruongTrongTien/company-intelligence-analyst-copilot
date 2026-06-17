# API Reference

This page documents implemented API behavior. Planned endpoints are listed separately so callers do not assume they exist.

Base URL for local development:

```text
http://localhost:8000
```

The backend app is created by `app.main:create_app`.

## Error Shape

Expected service errors return this shape:

```json
{
  "detail": {
    "code": "not_found",
    "message": "Ingestion job was not found."
  }
}
```

Current implemented service error codes:

| Code | HTTP status | Used by |
| --- | ---: | --- |
| `not_found` | 404 | Missing ingestion job or trace lookup. |

Validation-style ingestion failures are stored as ingestion jobs with `status: validation_error`. They are not currently returned as HTTP error responses.

## `GET /api/health`

Checks that the API process can respond and that the configured runtime database connection can answer a lightweight ping.

### Response

```json
{
  "status": "healthy",
  "database": "ready",
  "version": "configured"
}
```

### Notes

- The route runs `SELECT 1` against the configured runtime database.
- When the database check fails, the route returns HTTP `503` with the same JSON shape:

```json
{
  "status": "degraded",
  "database": "unavailable",
  "version": "configured"
}
```

## `GET /api/companies`

Returns current indexed company coverage derived from persisted companies, documents, chunks, and the latest linked ingestion job.

### Response

```json
[
  {
    "ticker": "NVDA",
    "name": "NVIDIA Corporation",
    "cik": "0001045810",
    "document_count": 1,
    "chunk_count": 3,
    "metric_count": 0,
    "latest_filing_date": "2025-02-26",
    "last_successful_ingestion_at": "2026-06-17T05:10:48.362164",
    "ingestion_status": "succeeded"
  }
]
```

### Notes

- Rows are sorted by `ticker` ascending.
- Only companies with persisted document coverage are returned.
- `metric_count` is currently always `0` in this vertical slice.
- `last_successful_ingestion_at` comes from the latest successful linked ingestion job for the company.
- `ingestion_status` comes from the latest linked ingestion job for the company.

## `POST /api/ingest/company`

Runs the deterministic fixture ingestion path synchronously.

### Request Body

```json
{
  "ticker": "NVDA",
  "filing_types": ["10-K"],
  "start_date": "2025-01-01",
  "end_date": "2026-06-16"
}
```

| Field | Type | Required | Behavior |
| --- | --- | --- | --- |
| `ticker` | string | Yes | Uppercased by the service. Only `NVDA` is supported by the fixture path. |
| `filing_types` | string array | Yes | Uppercased by the service. Must include `10-K` for the NVDA fixture to ingest. |
| `start_date` | date string | No | If present, must be on or before `2025-02-26`. |
| `end_date` | date string | No | If present, must be on or after `2025-02-26`. |

### Successful Fixture Response

```json
{
  "job_id": "7d0d459d-c531-41c3-bbaf-847790395d0e",
  "ticker": "NVDA",
  "status": "succeeded",
  "documents_fetched": 1,
  "documents_parsed": 1,
  "chunks_indexed": 3,
  "metrics_stored": 0,
  "errors": []
}
```

### Unsupported Ticker Response

Unsupported tickers return HTTP 200 with a persisted validation-error job.

```json
{
  "job_id": "7d0d459d-c531-41c3-bbaf-847790395d0e",
  "ticker": "MSFT",
  "status": "validation_error",
  "documents_fetched": 0,
  "documents_parsed": 0,
  "chunks_indexed": 0,
  "metrics_stored": 0,
  "errors": [
    {
      "code": "unsupported_ticker",
      "message": "Only the NVDA fixture is available in this vertical slice."
    }
  ]
}
```

### Filters That Exclude The Fixture

If `ticker` is `NVDA` but the filing types or date range exclude the fixture filing, the service returns a validation-error job and creates no company, document, or chunks.

```json
{
  "ticker": "NVDA",
  "filing_types": ["10-Q"],
  "start_date": "2025-03-01",
  "end_date": "2026-06-16"
}
```

Expected job fields:

```json
{
  "status": "validation_error",
  "documents_fetched": 0,
  "documents_parsed": 0,
  "chunks_indexed": 0,
  "metrics_stored": 0,
  "errors": [
    {
      "code": "fixture_excluded_by_filters",
      "message": "The NVDA 10-K fixture is outside the requested filters."
    }
  ]
}
```

## `GET /api/ingest/jobs/{job_id}`

Returns a persisted ingestion job.

### Path Parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| `job_id` | UUID | Yes | Ingestion job id returned by `POST /api/ingest/company`. |

### Response

```json
{
  "job_id": "7d0d459d-c531-41c3-bbaf-847790395d0e",
  "ticker": "NVDA",
  "status": "succeeded",
  "documents_fetched": 1,
  "documents_parsed": 1,
  "chunks_indexed": 3,
  "metrics_stored": 0,
  "errors": []
}
```

### Missing Job

```json
{
  "detail": {
    "code": "not_found",
    "message": "Ingestion job was not found."
  }
}
```

## `POST /api/chat`

Runs deterministic grounded chat over the indexed fixture chunks.

### Request Body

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

| Field | Type | Required | Behavior |
| --- | --- | --- | --- |
| `question` | string | Yes | Scored against stored chunk text unless the question is unsupported. |
| `tickers` | string array | Yes | Uppercased before retrieval. The fixture slice has indexed `NVDA` after ingestion. |
| `filters.filing_types` | string array | No | Filters documents by API `filing_type` values such as `10-K`. |
| `filters.sections` | string array | No | Filters chunks by section labels such as `Risk Factors`. |

### Grounded Response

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
      "source_url": "https://www.sec.gov/Archives/edgar/data/1045810/fixture-nvda-2025-10k.htm",
      "excerpt": "We depend on third parties for manufacturing, assembly, testing, and packaging..."
    }
  ],
  "trace_id": "uuid"
}
```

### Insufficient Evidence Response

Unsupported vertical-slice questions return HTTP 200 with no citations and a trace id.
Unsupported checks currently include `private analyst report`, `stock price`,
`last week`, and exact `buy` or `sell` words.

```json
{
  "answer_type": "insufficient_evidence",
  "answer": "The indexed SEC filings and CompanyFacts metrics do not provide enough evidence to answer this question.",
  "citations": [],
  "trace_id": "uuid"
}
```

## `GET /api/traces/{trace_id}`

Returns the persisted retrieval and answer trace for a chat request.

### Response

```json
{
  "id": "uuid",
  "trace_type": "chat",
  "input": {
    "question": "What are NVIDIA's main risks from the latest 10-K?",
    "tickers": ["NVDA"]
  },
  "filters": {
    "filing_types": ["10-K"],
    "sections": ["Risk Factors"]
  },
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

### Missing Trace

```json
{
  "detail": {
    "code": "not_found",
    "message": "Trace was not found."
  }
}
```

## Planned Endpoints

These endpoints appear in design docs or implementation plans but are not implemented in the current backend.

| Endpoint | Planned purpose |
| --- | --- |
| `POST /api/reports/*` | Generate cited analyst reports. |
| `POST /api/evals/run` | Run benchmark evaluations. |

## Contract Tests

Current API behavior is covered by:

- `apps/backend/tests/test_companies_contract.py`
- `apps/backend/tests/test_chat_contract.py`
- `apps/backend/tests/test_health_contract.py`
- `apps/backend/tests/test_ingestion_contract.py`
- `apps/backend/tests/test_rag_unit.py`
- `apps/backend/tests/test_trace_contract.py`

Run contract tests:

```powershell
cd apps/backend
D:\personal-project\.venv\Scripts\python.exe -m pytest tests/test_companies_contract.py tests/test_chat_contract.py tests/test_health_contract.py tests/test_ingestion_contract.py tests/test_rag_unit.py tests/test_trace_contract.py -q
```
