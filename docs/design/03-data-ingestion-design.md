# Data Ingestion Design

## Goal

The ingestion system converts public SEC data into normalized documents, chunks, vectors, and financial metrics that support cited company research.

## Data Sources

| Source | Use |
| --- | --- |
| SEC company submissions | Resolve recent filings and filing metadata. |
| SEC filing documents | Retrieve 10-K, 10-Q, and selected 8-K text. |
| SEC CompanyFacts | Retrieve standardized financial metrics by company. |

## Supported Companies

Version 1 supports AAPL, MSFT, GOOGL, AMZN, NVDA, META, TSLA, AMD, INTC, and ORCL.

The system should allow additional tickers later, but the demo and evaluation set use the initial company set.

## Supported Filing Types

| Filing type | Purpose |
| --- | --- |
| 10-K | Annual business overview, risks, MD&A, financial statements. |
| 10-Q | Quarterly updates and recent performance changes. |
| 8-K | Selected material events. |

## Ingestion Job Lifecycle

| State | Meaning |
| --- | --- |
| queued | Job is accepted but not started. |
| running | Worker is fetching, parsing, chunking, or indexing data. |
| succeeded | All requested data was processed. |
| partial | Some documents or metrics failed, but usable data was indexed. |
| failed | No usable data was indexed. |

Each job stores:

- Job id.
- Requested ticker.
- CIK.
- Filing types.
- Date range.
- Started and completed timestamps.
- Document counts.
- Chunk counts.
- Metric counts.
- Error records.

## SEC Client Responsibilities

The SEC client must:

- Resolve ticker to CIK.
- Fetch company submissions for the CIK.
- Filter filings by form type and date range.
- Download primary filing documents.
- Fetch CompanyFacts JSON.
- Use a configured SEC user agent.
- Apply request throttling and retry behavior.

## Document Normalization

Each SEC filing becomes one `Document`.

Required document fields:

| Field | Description |
| --- | --- |
| `id` | Internal document id. |
| `company_id` | Linked company. |
| `ticker` | Company ticker. |
| `cik` | SEC CIK. |
| `accession_number` | SEC accession number. |
| `form_type` | 10-K, 10-Q, or 8-K. |
| `filing_date` | SEC filing date. |
| `period_end_date` | Period end date when available. |
| `source_url` | SEC source URL. |
| `title` | Human-readable document title. |
| `raw_storage_path` | Location of raw filing text or HTML. |
| `text_hash` | Hash for change detection and idempotency. |
| `parse_status` | succeeded, partial, or failed. |

## Section Extraction

The parser should identify common filing sections when available:

| Section | Filing type | Use |
| --- | --- | --- |
| Business | 10-K | Company overview. |
| Risk Factors | 10-K, 10-Q | Risk analysis and comparison. |
| MD&A | 10-K, 10-Q | Performance discussion. |
| Financial Statements | 10-K, 10-Q | Metric grounding and context. |
| Legal Proceedings | 10-K, 10-Q | Regulatory and litigation signals. |
| Controls and Procedures | 10-K, 10-Q | Governance signals. |
| Event Summary | 8-K | Material event context. |

If exact section extraction fails, the parser stores the document with coarse section labels and records a parse warning.

## Chunking Inputs

The chunker receives normalized text with:

- Ticker.
- Company id.
- Document id.
- Form type.
- Filing date.
- Section label.
- Source URL.
- Character offsets or source offsets when available.

## Idempotency

Ingestion should be safe to rerun.

Rules:

- A filing is unique by CIK and accession number.
- A document update replaces parsed text and chunks only when the source hash changes.
- Re-ingesting the same unchanged filing does not create duplicate chunks.
- Metric records are upserted by company, concept, fiscal period, unit, and filed date.

## Retry And Rate-Limit Behavior

| Condition | Behavior |
| --- | --- |
| HTTP 429 | Back off and retry. |
| HTTP 5xx | Retry with backoff. |
| HTTP 4xx except 429 | Store non-retryable error. |
| Parse exception | Store document-level parse error and continue. |
| Embedding exception | Retry chunk batch, then mark indexing failure if retries fail. |

## CompanyFacts Normalization

Each financial metric record stores:

- Company id.
- Ticker.
- CIK.
- Taxonomy.
- Concept.
- Label.
- Description.
- Unit.
- Value.
- Fiscal year.
- Fiscal period.
- Form type.
- Filed date.
- Frame when available.

Metrics should be queryable by ticker, concept, fiscal year, fiscal period, and unit.

## Ingestion Acceptance Criteria

- Each initial company can be resolved to a CIK.
- The worker can ingest at least the latest 10-K and latest 10-Q per company.
- Filing records are idempotent by CIK and accession number.
- Each parsed chunk includes company, filing type, filing date, section, document id, and source URL.
- CompanyFacts metrics are stored separately from document chunks.
- Partial failures are visible in ingestion status and do not erase successful prior data.

## Filing Selection Rules

Default filing selection for version 1:

| Filing type | Selection rule |
| --- | --- |
| 10-K | Latest two annual filings when available. |
| 10-Q | Latest four quarterly filings when available. |
| 8-K | Latest ten filings, limited to filings with extractable primary document text. |

The ingestion request may specify a date range. When a date range is provided, the worker applies both the date filter and the filing-type limit.

## Parser Strategy

The parser should use a layered strategy:

1. Preserve raw downloaded content for audit and reprocessing.
2. Remove script, style, table-of-contents noise, duplicate whitespace, and inline XBRL artifacts when they obscure text.
3. Extract section headings with form-specific patterns.
4. Attach section labels to text spans.
5. Store parser warnings instead of dropping documents when section detection is incomplete.

The parser should prefer useful text over perfect filing reconstruction. Tables can be preserved as plain text when conversion is readable.

## Chunk Preparation Rules

The ingestion system prepares chunks with these constraints:

- Do not create chunks from empty or boilerplate-only text.
- Keep chunks within one document and one section.
- Preserve chunk order with `chunk_index`.
- Store character offsets when available.
- Store source metadata directly on each chunk for citation display.
- Mark chunks as `embedding_status: pending` before embedding.

## Ingestion Error Records

Each error record should include:

- `stage`: ticker_resolution, submissions_fetch, filing_download, parse, chunk, embedding, metrics_fetch, metrics_normalization.
- `severity`: warning or error.
- `message`: user-readable summary.
- `raw_detail`: short technical detail safe for local logs.
- `retryable`: true or false.
- `created_at`.

## Data Freshness

Version 1 uses manual refresh. A user or demo script starts ingestion. Scheduled refresh is deferred.

The company index should show:

- Latest filing date in the database.
- Last successful ingestion time.
- Last partial or failed ingestion time when applicable.
