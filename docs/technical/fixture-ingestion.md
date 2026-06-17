# Fixture Ingestion

This page explains the deterministic fixture ingestion path for implementers and verifiers.

## Purpose

Fixture ingestion gives the project a repeatable backend workflow before live SEC ingestion exists. It creates one company, one document, and three chunks from a local NVIDIA 10-K excerpt.

Use fixture ingestion when you need to:

- Verify the backend persistence path.
- Seed a small local corpus for later company coverage and RAG tasks.
- Test API contracts without network calls.

Do not use fixture ingestion as proof of live SEC coverage. It is local demo data.

## Supported Fixture

| Field | Value |
| --- | --- |
| Ticker | `NVDA` |
| Company | `NVIDIA Corporation` |
| CIK | `0001045810` |
| Filing type | `10-K` |
| Filing date | `2025-02-26` |
| Accession number | `0001045810-25-000023` |
| Source URL | `https://www.sec.gov/Archives/edgar/data/1045810/fixture-nvda-2025-10k.htm` |
| Fixture file | `apps/backend/tests/fixtures/nvda_10k_excerpt.txt` |

## Parser Rules

The parser treats these exact lines as section headings:

- `Business`
- `Risk Factors`
- `Management Discussion and Analysis`

Blank lines are ignored. Text after a heading belongs to that heading until the next heading.

Repeated headings are preserved as separate parsed sections. The fixture has two `Risk Factors` sections.

## Chunker Rules

The fixture chunker creates exactly three chunks:

| Chunk index | Section | Content |
| ---: | --- | --- |
| `0` | `Business` | Business section text. |
| `1` | `Risk Factors` | First risk factors section. |
| `2` | `Risk Factors` | Second risk factors section plus Management Discussion and Analysis text. |

Token count is estimated with:

```python
max(1, len(text.split()))
```

Fixture ingestion passes `embedding_status: pending` when it stores chunks. This prevents future embedding work from treating fixture chunks as already embedded.

## Service Behavior

`IngestionService.ingest_fixture_company(...)` accepts:

- `ticker`
- `filing_types`
- `start_date`
- `end_date`

The service:

1. Uppercases `ticker`.
2. Uppercases all `filing_types`.
3. Converts string dates to `date` objects.
4. Creates a validation-error job for unsupported tickers.
5. Creates a validation-error job when the request excludes the NVDA 10-K fixture.
6. Creates a running job for matching NVDA requests.
7. Upserts the company.
8. Upserts the document.
9. Parses and chunks the fixture.
10. Replaces document chunks.
11. Marks the job `succeeded`.

The service flushes changes but does not commit. The API route commits after service completion.

## Happy Path Example

Request:

```json
{
  "ticker": "NVDA",
  "filing_types": ["10-K"],
  "start_date": "2025-01-01",
  "end_date": "2026-06-16"
}
```

Expected result:

```json
{
  "ticker": "NVDA",
  "status": "succeeded",
  "documents_fetched": 1,
  "documents_parsed": 1,
  "chunks_indexed": 3,
  "metrics_stored": 0,
  "errors": []
}
```

Database side effects:

- One `Company` row for `NVDA`.
- One `Document` row for the fixture 10-K.
- Three `DocumentChunk` rows.
- One `IngestionJob` row with `status: succeeded`.

## Validation-Error Jobs

Unsupported ticker:

```json
{
  "ticker": "MSFT",
  "filing_types": ["10-K"],
  "start_date": "2025-01-01",
  "end_date": "2026-06-16"
}
```

Expected job:

```json
{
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

Filters that exclude the fixture:

```json
{
  "ticker": "NVDA",
  "filing_types": ["10-Q"],
  "start_date": "2025-03-01",
  "end_date": "2026-06-16"
}
```

Expected job:

```json
{
  "status": "validation_error",
  "errors": [
    {
      "code": "fixture_excluded_by_filters",
      "message": "The NVDA 10-K fixture is outside the requested filters."
    }
  ]
}
```

The service creates no company, document, or chunks for validation-error jobs.

## Verification

Run fixture ingestion tests:

```powershell
cd apps/backend
D:\personal-project\.venv\Scripts\python.exe -m pytest tests/test_fixture_ingestion.py tests/test_ingestion_contract.py -q
```

Expected result:

```text
7 passed
```

