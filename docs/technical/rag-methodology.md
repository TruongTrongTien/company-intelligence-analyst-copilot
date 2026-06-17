# RAG Methodology

This page explains the intended RAG methodology for implementers. The current repository has deterministic fixture-backed retrieval, cited chat, citation-id validation, and trace lookup for the vertical slice.

## Goal

The RAG system should answer analyst questions only when the indexed corpus contains enough evidence. It should return cited answers for supported questions and explicit insufficient-evidence responses for unsupported questions.

The system should prefer a short, grounded answer over a fluent answer that cannot be traced to source text.

## Evidence Sources

Version 1 evidence sources:

| Source | Purpose | Current status |
| --- | --- | --- |
| SEC filing text | Primary evidence for business, risk, strategy, and management discussion questions. | Fixture-only ingestion exists. Live SEC ingestion is planned. |
| SEC CompanyFacts metrics | Numeric financial facts and trend support. | Planned. |
| Internal traces | Debug retrieval and generation behavior. | Chat trace writing and trace lookup are implemented. |

Excluded sources:

- Paid news feeds
- Unrestricted web browsing
- Social media
- Private analyst reports
- Investment recommendations

## Retrieval Inputs

A retrieval request should include:

| Input | Description |
| --- | --- |
| `question` | Analyst question. |
| `tickers` | One or more uppercase tickers. |
| `filing_types` | Optional filing type filter such as `10-K`. |
| `sections` | Optional filing section filter such as `Risk Factors`. |
| `start_date` and `end_date` | Optional filing date range. |

The current planned vertical slice starts with:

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

## Chunking Methodology

Chunks should be section-aware because SEC filings use section structure as useful retrieval metadata.

Default chunking policy for the full system:

- Split inside filing sections before using arbitrary text windows.
- Preserve section labels.
- Preserve source URL, filing type, filing date, accession number, document id, and chunk order.
- Estimate or count tokens for prompt budgeting.
- Keep chunk text large enough to preserve meaning and small enough for reranking and citation display.

Current fixture chunking:

- Creates three deterministic chunks.
- Uses exact heading boundaries.
- Combines the second `Risk Factors` section with `Management Discussion and Analysis` to match the vertical slice contract.
- Marks chunks as `embedding_status: pending`.

## Retrieval Pipeline

The target RAG retrieval pipeline has six stages.

Current vertical-slice behavior is intentionally smaller:

- Retrieves over stored fixture chunks only.
- Applies ticker, filing type, and section filters before scoring.
- Answers only risk-oriented questions in this vertical slice; other supported-source questions return insufficient evidence until broader answer assembly exists.
- Scores chunks by unique case-insensitive keyword overlap between question words and chunk text.
- Ignores common stopwords, normalizes simple plurals, and includes section labels for section-aware matching.
- Drops zero-overlap chunks so unrelated in-corpus questions return insufficient evidence.
- Treats questions containing `private analyst report`, `stock price`, or `last week` as unsupported.
- Treats exact `buy` and `sell` words as unsupported.
- Returns up to three chunks ordered by score, then chunk order.
- Assigns stable evidence ids `C1`, `C2`, and `C3`.
- Returns deterministic mock answer text for supported NVDA risk questions.

The current slice does not call an LLM, create embeddings, run vector retrieval, rerank with a model, or retry generation after validation failure.

### 1. Metadata Filtering

Filter by:

- ticker
- filing type
- filing date
- section

Filtering happens before scoring so the model does not see evidence from the wrong company or filing scope.

### 2. Keyword Retrieval

Keyword retrieval should capture exact terms, accounting labels, named entities, and filing language.

Examples:

- `supply constraints`
- `export controls`
- `data center`
- `Risk Factors`

### 3. Vector Retrieval

Vector retrieval should capture semantic matches when wording differs between the question and source text.

Example:

- Question: "What could limit NVIDIA's chip sales?"
- Source: "Export controls and regulatory restrictions on advanced chips may reduce demand or limit sales."

### 4. Candidate Merge

Merge keyword and vector candidates by `chunk_id`. Preserve the best available score from each retrieval method and keep the source metadata needed for citations.

### 5. Reranking

Rerank merged candidates by relevance to the question. Reranking should prefer:

- evidence that directly answers the question,
- latest filings when the question asks for current state,
- multiple companies when the question is comparative,
- risk-factor sections when the question asks about risks.

### 6. Evidence Pack Assembly

Build a compact evidence pack with stable citation ids.

```json
{
  "question": "What are NVIDIA's main risks from the latest 10-K?",
  "tickers": ["NVDA"],
  "evidence": [
    {
      "citation_id": "C1",
      "chunk_id": "uuid",
      "ticker": "NVDA",
      "company_name": "NVIDIA Corporation",
      "filing_type": "10-K",
      "filing_date": "2025-02-26",
      "section": "Risk Factors",
      "source_url": "https://www.sec.gov/Archives/edgar/data/1045810/fixture-nvda-2025-10k.htm",
      "text": "We depend on third parties for manufacturing..."
    }
  ]
}
```

## Answer Policy

Generated answers must follow these rules:

- Use only evidence in the evidence pack.
- Cite every material claim.
- Return `insufficient_evidence` when evidence does not answer the question.
- Do not provide investment advice.
- Do not use private reports, market prices, or recent events unless they are indexed evidence.

Current planned answer types:

| Answer type | Meaning |
| --- | --- |
| `grounded_answer` | Evidence supports the answer and citations are valid. |
| `insufficient_evidence` | Indexed evidence is missing, outside scope, or not relevant enough. |
| `partial_answer` | Planned for later. Evidence supports part of the question. |

## Citation Validation

Citation validation protects the system from unsupported LLM output.

Current vertical-slice validation verifies that each requested `citation_id` exists in the evidence pack.

The target validation should also verify:

- Every cited id exists in the evidence pack.
- Every material claim has at least one citation.
- A `grounded_answer` has at least one citation.
- Comparison answers cite evidence for each requested company when available.

If validation fails, the target behavior is:

1. Retry generation once with the same evidence pack and clearer citation instructions.
2. If validation fails again, return `insufficient_evidence`.
3. Store the failure in the trace.

## Insufficient-Evidence Policy

Return `insufficient_evidence` when:

- retrieval returns no chunks,
- chunks match the wrong company,
- chunks match the wrong filing type or section,
- retrieved chunks do not support the requested claim,
- the question asks about private analyst reports, stock price, buy/sell advice, or recent events outside the corpus,
- citation validation fails after retry.

Example:

```json
{
  "answer_type": "insufficient_evidence",
  "answer": "The indexed SEC filings and CompanyFacts metrics do not provide enough evidence to answer this question.",
  "citations": [],
  "trace_id": "uuid"
}
```

## Trace Methodology

Every chat call persists a trace that can be read through `GET /api/traces/{trace_id}`. The `RetrievalTrace` model has fields for:

- input question,
- filters,
- combined candidates,
- keyword candidates,
- vector candidates,
- reranked candidates,
- final evidence,
- model calls,
- output,
- citation validation,
- metrics,
- errors.

Traces are for debugging and evaluation. They are not a substitute for citation display in the product UI.

## Current Implementation Status

Implemented now:

- Storage models for document chunks, citations, chat messages, and retrieval traces.
- Fixture chunks that can become retrieval candidates in later tasks.
- `embedding_status: pending` for fixture-ingested chunks.
- deterministic keyword-overlap retrieval over fixture chunks,
- evidence pack assembly with `C1`, `C2`, and `C3` citation ids,
- citation-id validation,
- chat service and `POST /api/chat`,
- trace persistence and `GET /api/traces/{trace_id}`.

Not implemented yet:

- vector retrieval,
- embeddings,
- reranking,
- real LLM generation,
- claim-level citation validation,
- retry on citation validation failure.
