# Database Schema Design

## Goal

The database stores public company metadata, SEC filings, parsed chunks, financial metrics, retrieval traces, reports, and evaluation results. Hosted Supabase Postgres is the single system of record for version 1. pgvector stores embeddings beside relational metadata.

Runtime access uses the session pooler by default, direct connections are optional for long-lived runtimes, and schema changes run through the transaction pooler with Alembic.

## Schema Principles

- Keep source documents, chunks, metrics, generated outputs, and traces separate.
- Use UUID primary keys for internal records.
- Use unique constraints for SEC identities and ingestion idempotency.
- Store citation metadata on chunks so answers can be rendered without reparsing documents.
- Store full trace details as JSON where the shape is diagnostic and changes often.
- Add relational columns for fields that need filtering, joining, or indexing.

## Tables

### `companies`

| Column | Type | Constraint |
| --- | --- | --- |
| `id` | UUID | Primary key |
| `ticker` | Text | Unique, not null |
| `name` | Text | Not null |
| `cik` | Text | Unique, not null |
| `exchange` | Text | Nullable |
| `created_at` | Timestamp | Not null |
| `updated_at` | Timestamp | Not null |

Indexes:

- Unique index on `ticker`.
- Unique index on `cik`.

### `documents`

| Column | Type | Constraint |
| --- | --- | --- |
| `id` | UUID | Primary key |
| `company_id` | UUID | Foreign key to `companies.id` |
| `accession_number` | Text | Not null |
| `form_type` | Text | Not null |
| `filing_date` | Date | Not null |
| `period_end_date` | Date | Nullable |
| `source_url` | Text | Not null |
| `title` | Text | Not null |
| `raw_storage_path` | Text | Nullable |
| `text_hash` | Text | Not null |
| `parse_status` | Text | Not null |
| `parse_warnings` | JSONB | Not null, default empty array |
| `created_at` | Timestamp | Not null |
| `updated_at` | Timestamp | Not null |

Constraints:

- Unique constraint on `company_id` and `accession_number`.
- `form_type` must be `10-K`, `10-Q`, or `8-K`.
- `parse_status` must be `succeeded`, `partial`, or `failed`.

Indexes:

- `company_id`, `form_type`, `filing_date`.
- `accession_number`.

### `document_chunks`

| Column | Type | Constraint |
| --- | --- | --- |
| `id` | UUID | Primary key |
| `document_id` | UUID | Foreign key to `documents.id` |
| `company_id` | UUID | Foreign key to `companies.id` |
| `chunk_index` | Integer | Not null |
| `section` | Text | Not null |
| `text` | Text | Not null |
| `token_count` | Integer | Not null |
| `char_start` | Integer | Nullable |
| `char_end` | Integer | Nullable |
| `source_url` | Text | Not null |
| `embedding` | Vector | Nullable until embedded |
| `embedding_model` | Text | Nullable |
| `embedding_status` | Text | Not null |
| `text_search` | TSVECTOR | Generated or maintained |
| `created_at` | Timestamp | Not null |

Constraints:

- Unique constraint on `document_id` and `chunk_index`.
- `embedding_status` must be `pending`, `succeeded`, or `failed`.

Indexes:

- `company_id`, `section`.
- `document_id`, `chunk_index`.
- HNSW or IVFFlat index on `embedding` after embeddings exist.
- GIN index on `text_search`.

### `financial_metrics`

| Column | Type | Constraint |
| --- | --- | --- |
| `id` | UUID | Primary key |
| `company_id` | UUID | Foreign key to `companies.id` |
| `taxonomy` | Text | Not null |
| `concept` | Text | Not null |
| `label` | Text | Nullable |
| `description` | Text | Nullable |
| `unit` | Text | Not null |
| `value` | Numeric | Not null |
| `fiscal_year` | Integer | Nullable |
| `fiscal_period` | Text | Nullable |
| `form_type` | Text | Nullable |
| `filed_date` | Date | Nullable |
| `frame` | Text | Nullable |
| `created_at` | Timestamp | Not null |

Constraints:

- Unique constraint on `company_id`, `taxonomy`, `concept`, `unit`, `fiscal_year`, `fiscal_period`, `filed_date`, and `frame`.

Indexes:

- `company_id`, `concept`, `fiscal_year`.
- `company_id`, `unit`.

### `ingestion_jobs`

| Column | Type | Constraint |
| --- | --- | --- |
| `id` | UUID | Primary key |
| `ticker` | Text | Not null |
| `company_id` | UUID | Nullable foreign key to `companies.id` |
| `status` | Text | Not null |
| `filing_types` | JSONB | Not null |
| `start_date` | Date | Nullable |
| `end_date` | Date | Nullable |
| `documents_fetched` | Integer | Not null, default 0 |
| `documents_parsed` | Integer | Not null, default 0 |
| `chunks_indexed` | Integer | Not null, default 0 |
| `metrics_stored` | Integer | Not null, default 0 |
| `errors` | JSONB | Not null, default empty array |
| `started_at` | Timestamp | Nullable |
| `completed_at` | Timestamp | Nullable |
| `created_at` | Timestamp | Not null |

Allowed `status` values:

- `queued`
- `running`
- `succeeded`
- `partial`
- `failed`

### `chat_sessions` And `chat_messages`

`chat_sessions` stores conversation-level metadata. `chat_messages` stores user and assistant turns.

`chat_messages` should include:

- `id`
- `session_id`
- `role`: user or assistant
- `content`
- `answer_type`
- `selected_tickers`
- `citations`
- `trace_id`
- `created_at`

### `retrieval_traces`

| Column | Type | Constraint |
| --- | --- | --- |
| `id` | UUID | Primary key |
| `trace_type` | Text | chat, report, or evaluation |
| `input` | JSONB | Not null |
| `filters` | JSONB | Not null |
| `keyword_candidates` | JSONB | Not null |
| `vector_candidates` | JSONB | Not null |
| `reranked_candidates` | JSONB | Not null |
| `final_evidence` | JSONB | Not null |
| `model_calls` | JSONB | Not null |
| `output` | JSONB | Nullable |
| `citation_validation` | JSONB | Not null |
| `metrics` | JSONB | Not null |
| `errors` | JSONB | Not null |
| `created_at` | Timestamp | Not null |

Indexes:

- `trace_type`, `created_at`.

### `citations`

Stores normalized citations for chat messages and reports.

Columns:

- `id`
- `citation_label`
- `chunk_id`
- `chat_message_id`
- `report_id`
- `ticker`
- `filing_type`
- `filing_date`
- `section`
- `source_url`
- `excerpt`
- `display_order`

Exactly one of `chat_message_id` or `report_id` should be present.

### `generated_reports`

Columns:

- `id`
- `report_type`
- `status`
- `input`
- `markdown`
- `sections`
- `trace_id`
- `model_config`
- `created_at`

Allowed report types:

- `company_brief`
- `risk_summary`
- `risk_change`
- `comparison_memo`

### `evaluation_questions`

Columns:

- `id`
- `benchmark_id`
- `category`
- `question`
- `tickers`
- `expected_behavior`
- `expected_filing_types`
- `expected_sections`
- `evidence_hints`
- `review_notes`

### `evaluation_runs` And `evaluation_results`

`evaluation_runs` stores run configuration and aggregate metrics.

`evaluation_results` stores one row per question:

- `id`
- `run_id`
- `question_id`
- `trace_id`
- `answer_type`
- `retrieval_hit`
- `citation_validity`
- `citation_coverage`
- `faithfulness_score`
- `latency_ms`
- `estimated_cost`
- `error`

## Migration Order

1. Enable UUID support and pgvector extension.
2. Create `companies`.
3. Create `documents`.
4. Create `document_chunks`.
5. Create `financial_metrics`.
6. Create `ingestion_jobs`.
7. Create chat, trace, citation, and report tables.
8. Create evaluation tables.
9. Add full-text and vector indexes after required columns exist.

## Database Acceptance Criteria

- Every entity in `06-api-and-data-model.md` maps to a table.
- Chunk records support both citation display and retrieval filtering.
- Metrics are queryable without joining through chunks.
- Re-ingesting the same SEC accession number does not duplicate documents.
- Evaluation results link to traces.
