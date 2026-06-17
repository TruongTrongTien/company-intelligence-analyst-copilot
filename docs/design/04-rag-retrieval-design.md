# RAG And Retrieval Design

## Goal

The RAG system answers analyst questions using retrieved SEC evidence. It must prefer grounded, cited responses over fluent unsupported text.

## Retrieval Inputs

The RAG service accepts:

- User question.
- One or more tickers.
- Optional filing types.
- Optional date range.
- Optional section filters.
- Optional retrieval configuration for evaluation runs.

## Chunking Strategy

Chunks are section-aware.

Default behavior:

- Split inside filing sections rather than across unrelated sections.
- Target 700 to 1,000 tokens per chunk.
- Use 100 to 150 token overlap for long sections.
- Preserve section label, filing date, form type, source URL, accession number, and document id.
- Store chunk order for reconstructing local context.

Chunk metadata:

| Field | Use |
| --- | --- |
| `chunk_id` | Citation and retrieval identity. |
| `document_id` | Link to filing. |
| `company_id` | Company filter. |
| `ticker` | Query filter and UI display. |
| `form_type` | Filing-type filter. |
| `filing_date` | Date filter and citation display. |
| `section` | Section filter and prompt context. |
| `source_url` | Citation link. |
| `text` | Evidence text. |
| `embedding` | Vector search. |
| `tsvector` | Keyword search. |

## Hybrid Retrieval

The system combines:

- PostgreSQL full-text search for exact terms, accounting terms, filing labels, and named entities.
- pgvector similarity search for semantic matches.
- Metadata filters for ticker, filing type, filing date, and section.

Vertical-slice note: Task 5 implements deterministic keyword-overlap scoring over stored fixture chunks only. Vector retrieval, model reranking, and configurable hybrid limits remain target behavior.

Default retrieval process:

1. Apply metadata filters.
2. Retrieve top keyword candidates.
3. Retrieve top vector candidates.
4. Merge candidates by chunk id.
5. Normalize scores.
6. Produce a candidate pool for reranking.

## Reranking

The reranker orders merged candidates by relevance to the user question.

Default behavior:

- Rerank the top 40 candidates.
- Keep the top 8 to 12 chunks for prompt assembly.
- Preserve company diversity for comparison questions.
- Prefer latest filings when relevance scores are close and the question does not ask for historical comparison.

## Prompt Assembly

The prompt assembler creates an evidence pack with:

- Question.
- Selected companies.
- Answer policy.
- Evidence chunks with stable citation ids.
- Required response schema.

Answer policy:

- Use only provided evidence.
- Cite every material claim.
- Do not infer financial advice.
- Say evidence is insufficient when retrieved chunks do not answer the question.
- Separate facts from interpretation.

## Citation Policy

Every citation must include:

- Citation id.
- Chunk id.
- Ticker.
- Company name.
- Filing type.
- Filing date.
- Section.
- Source URL.
- Excerpt.

The backend validates that every cited chunk id appears in the retrieved evidence pack.

## Insufficient-Evidence Behavior

The system returns an insufficient-evidence response when:

- Retrieval returns no relevant chunks.
- Retrieved chunks are about the wrong company.
- Retrieved chunks do not support the requested claim.
- The question asks for data outside the indexed source scope.
- The LLM produces unsupported citation ids after one retry.

Example response shape:

```json
{
  "answer_type": "insufficient_evidence",
  "answer": "The indexed SEC filings and CompanyFacts metrics do not provide enough evidence to answer this question.",
  "citations": [],
  "trace_id": "uuid"
}
```

## Retrieval Traces

Every RAG call stores a retrieval trace with:

- User question.
- Selected tickers and filters.
- Keyword candidates and scores.
- Vector candidates and scores.
- Reranked candidates and scores.
- Final evidence chunks.
- Prompt token estimate.
- LLM model.
- Answer.
- Citations.
- Latency.
- Estimated cost.
- Error state when applicable.

## Supported Question Types

| Question type | Example |
| --- | --- |
| Factual lookup | What are NVIDIA's main business segments? |
| Risk analysis | What are Microsoft's key AI-related risks? |
| Financial metric | How has Amazon revenue changed over the last three fiscal years? |
| Comparison | Compare AMD and Intel risk factors related to supply chain constraints. |
| Change analysis | What changed in Tesla's risk factors between the latest two 10-K filings? |

## RAG Acceptance Criteria

- Retrieval supports ticker, filing type, date, and section filters.
- Hybrid retrieval uses both full-text and vector search.
- Reranking occurs before prompt assembly.
- Chat responses include citations or insufficient-evidence output.
- Citation ids are validated against retrieved chunks.
- Retrieval traces are persisted for chat, reports, and evaluation runs.

## Retrieval Configuration Defaults

| Setting | Default |
| --- | --- |
| Keyword candidate limit | 40 chunks |
| Vector candidate limit | 40 chunks |
| Rerank input limit | 60 merged chunks |
| Final evidence limit | 8 to 12 chunks |
| Minimum final evidence chunks | 2 for grounded answers |
| Comparison company coverage | At least 2 chunks per selected company when available |
| Latest filing tie-break | Prefer newer filing when scores are close and the question is not historical |

These values should be configurable for evaluation runs.

## Evidence Pack Format

The prompt assembler should produce an evidence pack with stable citation ids:

```json
{
  "question": "Compare AMD and Intel supply-chain risks.",
  "tickers": ["AMD", "INTC"],
  "evidence": [
    {
      "citation_id": "C1",
      "chunk_id": "uuid",
      "ticker": "AMD",
      "company_name": "Advanced Micro Devices, Inc.",
      "filing_type": "10-K",
      "filing_date": "2025-02-05",
      "section": "Risk Factors",
      "text": "Evidence excerpt used by the model."
    }
  ]
}
```

The generated answer may cite only `citation_id` values present in the evidence pack.

Task 5 uses the flat chat API response shape:

```json
{
  "answer_type": "grounded_answer",
  "answer": "Short answer.",
  "citations": [],
  "trace_id": "uuid"
}
```

## Answer Schema

The future LLM adapter should parse responses into this logical shape:

```json
{
  "answer_type": "grounded_answer",
  "summary": "Short answer.",
  "claims": [
    {
      "text": "A material claim.",
      "citation_ids": ["C1", "C2"]
    }
  ],
  "limitations": ["Relevant caveat."],
  "suggested_next_questions": ["Follow-up question."]
}
```

Allowed `answer_type` values:

- `grounded_answer`
- `insufficient_evidence`
- `partial_answer`

## Citation Validation Rules

Validation fails when:

- A cited `citation_id` does not exist in the evidence pack.
- A material claim has no citation.
- An answer marked `grounded_answer` has zero citations.
- A comparison answer cites only one company when multiple companies were requested and evidence existed for more than one company.

Task 5 validates citation ids only. Future LLM-backed validation should retry generation once with the same evidence pack. If the second attempt fails, return `insufficient_evidence` with a trace explaining citation validation failure.

## Retrieval Tuning Workflow

Use evaluation traces to tune:

1. Chunk size and overlap.
2. Keyword and vector candidate limits.
3. Reranker prompt or model.
4. Section filters for report workflows.
5. Insufficient-evidence thresholds.

Do not tune against one hand-picked demo question only. Use the benchmark categories in `08-evaluation-and-observability.md`.
