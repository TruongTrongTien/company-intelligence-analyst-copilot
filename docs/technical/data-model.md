# Data Model

This page documents the SQLAlchemy model layer for maintainers and implementers. The models live in `apps/backend/app/db/models.py`.

## Storage Engine

The project uses SQLAlchemy 2 typed declarative models.

Persistent runtime target:

```text
Supabase Postgres via SQLAlchemy
```

Runtime connection precedence:

```text
DIRECT_DATABASE_URL -> DATABASE_URL
```

Migration connection precedence:

```text
MIGRATION_DATABASE_URL -> DATABASE_URL
```

Recommended Supabase usage in this repo:

- `DATABASE_URL`: session pooler runtime URL.
- `DIRECT_DATABASE_URL`: optional direct Postgres URL for long-lived runtimes that support it.
- `MIGRATION_DATABASE_URL`: transaction-pooler URL for Alembic bootstrap and schema changes.

The initial schema is tracked in `apps/backend/alembic/versions/20260617_0001_initial_schema.py`.

## Entity Relationship Summary

```mermaid
erDiagram
    Company ||--o{ Document : owns
    Company ||--o{ DocumentChunk : owns
    Company ||--o{ IngestionJob : has
    Document ||--o{ DocumentChunk : contains
    Document ||--o{ Citation : cited_by
    DocumentChunk ||--o{ Citation : cited_by
    ChatSession ||--o{ ChatMessage : contains
    ChatSession ||--o{ RetrievalTrace : has
    RetrievalTrace ||--o{ ChatMessage : explains
    ChatMessage ||--o{ Citation : includes
```

## Core Tables

### `companies`

Stores normalized company identity.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | UUID | Primary key. |
| `ticker` | string | Unique, indexed, uppercased by repository/service code. |
| `name` | string | Display company name. |
| `cik` | string | Unique SEC CIK. |
| `exchange` | string or null | Optional. |
| `created_at` | datetime | UTC-like naive timestamp from `utc_now()`. |
| `updated_at` | datetime | Updated by SQLAlchemy `onupdate`. |

Repository behavior:

- `CompanyRepository.upsert_company(...)` upserts by uppercase ticker.
- Existing company records update `name` and `cik`.
- `CompanyRepository.list_company_coverage()` returns one aggregated row per company with persisted documents, chunk counts, latest filing date, and the latest linked ingestion status.

### `documents`

Stores a parsed source filing or document.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | UUID | Primary key. |
| `company_id` | UUID | Foreign key to `companies.id`. |
| `accession_number` | string | Unique with `company_id`. |
| `form_type` | string | Indexed. Example: `10-K`. |
| `filing_date` | date | SEC filing date. |
| `period_end_date` | date or null | Optional. |
| `source_url` | text | Source URL for citations. |
| `title` | string | Display title. |
| `raw_storage_path` | text or null | Optional future raw artifact path. |
| `text_hash` | string | Idempotency and content-change signal. |
| `parse_status` | string | Example: `succeeded`. |
| `parse_warnings` | JSON list | Mutable JSON list. |

Repository behavior:

- `DocumentRepository.upsert_document(...)` upserts by `(company_id, accession_number)`.
- Existing document records update metadata fields.

### `document_chunks`

Stores retrievable evidence units.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | UUID | Primary key. |
| `document_id` | UUID | Foreign key to `documents.id`. |
| `company_id` | UUID | Foreign key to `companies.id`. |
| `chunk_index` | integer | Stable order inside the document. Unique with `document_id`. |
| `section` | string | Filing section label. |
| `text` | text | Chunk content. |
| `token_count` | integer | Estimated token count. |
| `source_url` | text | Source URL copied from document. |
| `page_number` | integer or null | Optional future source locator. |
| `char_start` | integer or null | Optional future source locator. |
| `char_end` | integer or null | Optional future source locator. |
| `embedding_model` | string or null | Future embedding model name. |
| `embedding_status` | string | Current fixture ingestion sets `pending`. Repository default is `succeeded` if caller omits a value. |
| `created_at` | datetime | Creation timestamp. |

Repository behavior:

- `ChunkRepository.replace_chunks(...)` deletes existing chunks for a document and inserts replacement chunks.
- `Citation.chunk_id` uses `ondelete="SET NULL"`, so historical citation display metadata can survive chunk replacement.

### `ingestion_jobs`

Stores ingestion lifecycle state and counts.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | UUID | Primary key. |
| `ticker` | string | Indexed, uppercased by repository. |
| `company_id` | UUID or null | Null for validation-error jobs that create no company. |
| `status` | string | Examples: `running`, `succeeded`, `validation_error`. |
| `filing_types` | JSON list | Requested filing types. |
| `start_date` | date or null | Requested date filter. |
| `end_date` | date or null | Requested date filter. |
| `documents_fetched` | integer | Count returned by ingestion service. |
| `documents_parsed` | integer | Count returned by ingestion service. |
| `chunks_indexed` | integer | Count returned by ingestion service. |
| `metrics_stored` | integer | Current fixture path stores `0`. |
| `errors` | JSON list | Mutable JSON list of structured errors. |
| `started_at` | datetime or null | Set for running NVDA fixture jobs. |
| `completed_at` | datetime or null | Set for terminal fixture jobs. |

Current status values used by code:

- `running`
- `succeeded`
- `validation_error`

### `retrieval_traces`

Stores retrieval and generation trace payloads. Task 5 writes chat traces and exposes them through `GET /api/traces/{trace_id}`.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | UUID | Primary key. |
| `trace_type` | string | Example future value: `chat`. |
| `input` | JSON object | User input payload. |
| `filters` | JSON object | Retrieval filters. |
| `candidates` | JSON list | Combined candidate chunks. |
| `keyword_candidates` | JSON list | Keyword retrieval output. |
| `vector_candidates` | JSON list | Vector retrieval output. |
| `reranked_candidates` | JSON list | Reranker output. |
| `final_evidence` | JSON list | Evidence sent to answer generation. |
| `model_calls` | JSON list | Model call metadata. |
| `output` | JSON object or null | Generated result. |
| `citation_validation` | JSON object | Citation validation result. |
| `metrics` | JSON object | Latency, cost, counts, or other diagnostics. |
| `errors` | JSON list | Structured trace errors. |
| `chat_session_id` | UUID or null | Optional link to chat session. |

For the deterministic chat slice, `candidates`, `final_evidence`, `output`, and `citation_validation` are populated by `POST /api/chat`. `vector_candidates` and `model_calls` may be empty until vector retrieval and real model calls are implemented.

### `chat_sessions`, `chat_messages`, and `citations`

These tables support future chat and report workflows.

`citations` has a check constraint:

```text
exactly one owner: chat_message_id or report_id
```

This lets a citation belong to either a chat message or a generated report, but not both.

## Repository Rules

- Repositories flush after writes so callers can use generated UUIDs immediately.
- Repositories do not commit. API routes or orchestration layers own transaction commit.
- Mutable JSON columns use `MutableList` or `MutableDict` where in-place mutation must persist.
- SQLite tests enable foreign keys explicitly.
- Runtime engine creation does not add SQLite-specific hooks. The test fixture owns SQLite foreign-key enforcement.

## Test Coverage

The data model is covered by `apps/backend/tests/test_models_and_repositories.py`.

Important behaviors under test:

- Company upsert normalizes ticker case.
- Documents and chunks store citation metadata.
- Chunk replacement preserves historical citation display data.
- Mutable JSON payloads track in-place changes.
- Citation owner constraint rejects citations with no owner.
- SQLite foreign keys are enabled.
