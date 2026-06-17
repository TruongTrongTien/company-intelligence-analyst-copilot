# Evaluation And Observability

## Goal

The project must make RAG quality measurable. Evaluation and traces should show whether retrieval found the right evidence, whether answers cite sources, and whether the system refuses unsupported questions.

## Benchmark Set

Version 1 uses 40 to 60 benchmark questions across the initial 10 companies.

Question categories:

| Category | Count | Example |
| --- | ---: | --- |
| Factual lookup | 10 to 15 | What are Apple's main reportable segments? |
| Risk analysis | 10 to 15 | What supply chain risks does NVIDIA describe in its latest 10-K? |
| Financial metric | 8 to 12 | How did Amazon revenue change over the last three fiscal years? |
| Company comparison | 8 to 12 | Compare AMD and Intel risks related to manufacturing capacity. |
| Insufficient evidence | 4 to 6 | What did a private analyst report say about Tesla last week? |

## Evaluation Question Record

Each benchmark question stores:

- Question.
- Category.
- Relevant tickers.
- Required filing types or metric concepts.
- Expected evidence hints.
- Expected answer behavior: grounded answer or insufficient evidence.
- Notes for human review.

## Retrieval Metrics

| Metric | Meaning |
| --- | --- |
| Retrieval hit rate | Whether expected evidence appears in top retrieved chunks. |
| Mean reciprocal rank | How high the first expected evidence chunk appears. |
| Company filter accuracy | Whether retrieved chunks match requested tickers. |
| Section accuracy | Whether retrieved chunks match the expected filing section. |
| Evidence diversity | Whether comparison questions retrieve evidence for each company. |

## Answer Metrics

| Metric | Meaning |
| --- | --- |
| Citation coverage | Percentage of material claims with citations. |
| Citation validity | Percentage of cited chunk ids that exist in the evidence pack. |
| Faithfulness score | Whether the answer is supported by cited evidence. |
| Insufficient-evidence correctness | Whether unsupported questions are refused. |
| Format compliance | Whether the response matches the expected structured schema. |

## Operational Metrics

| Metric | Meaning |
| --- | --- |
| End-to-end latency | Time from API request to response. |
| Retrieval latency | Time spent in keyword, vector, and reranking steps. |
| Generation latency | Time spent in model calls. |
| Token usage | Prompt and completion token estimates. |
| Estimated cost | Model cost estimate based on token usage. |
| Error rate | Failed requests by endpoint and error code. |

## Evaluation Run Flow

1. User starts an evaluation run from the dashboard.
2. Evaluation service loads benchmark questions.
3. Each question calls the same RAG service used by chat.
4. Retrieval, answer, citations, and metrics are stored.
5. Aggregate metrics are computed.
6. Dashboard displays run summary and per-question details.

## Faithfulness Review

Use a two-layer approach:

1. Programmatic checks validate citation ids, company filters, schema, and empty citation cases.
2. LLM-as-judge or human review scores whether cited evidence supports the answer.

The system should store the judge prompt, model, score, and rationale when LLM-as-judge is used.

## Trace Storage

Every chat, report, and evaluation item stores:

- Input question or workflow input.
- Filters.
- Retrieval candidates.
- Scores.
- Final evidence.
- Prompt metadata.
- Generated output.
- Citations.
- Validation result.
- Latency.
- Token usage.
- Estimated cost.
- Error state.

## Pass Criteria For Portfolio Demo

The demo should show one evaluation run that meets these minimum targets:

| Metric | Minimum target |
| --- | ---: |
| Retrieval hit rate | 75 percent |
| Citation validity | 100 percent |
| Citation coverage | 90 percent |
| Insufficient-evidence correctness | 80 percent |
| Median chat latency | Under 15 seconds locally with external model calls |

These targets are demo goals, not production guarantees.

## Observability Acceptance Criteria

- Every generated answer has a trace id.
- Every report has a trace id.
- Evaluation results link to underlying traces.
- The dashboard shows aggregate and per-question metrics.
- Failed benchmark questions remain inspectable.
- Token and cost estimates are visible for chat, reports, and evals.

## Benchmark Dataset Design

The benchmark set should be stored as versioned seed data. Each question record should include:

```json
{
  "id": "risk-nvda-001",
  "category": "risk_analysis",
  "question": "What supply chain risks does NVIDIA describe in its latest 10-K?",
  "tickers": ["NVDA"],
  "expected_behavior": "grounded_answer",
  "expected_filing_types": ["10-K"],
  "expected_sections": ["Risk Factors"],
  "evidence_hints": ["supply", "manufacturing", "inventory"],
  "review_notes": "Answer should cite latest 10-K risk factors."
}
```

## Metric Calculation Rules

| Metric | Calculation |
| --- | --- |
| Retrieval hit rate | Percent of questions where top final evidence includes expected section or evidence hint. |
| Mean reciprocal rank | Average reciprocal rank of first matching expected evidence item. |
| Citation validity | Percent of cited ids that appear in the evidence pack. |
| Citation coverage | Percent of material claims with at least one citation. |
| Insufficient-evidence correctness | Percent of unsupported questions answered with insufficient evidence. |
| Median latency | Median end-to-end response time for completed questions. |

## Trace Schema

Each trace should contain:

- `trace_id`
- `trace_type`: chat, report, or evaluation
- `input`
- `filters`
- `candidates`
- `keyword_candidates`
- `vector_candidates`
- `reranked_candidates`
- `final_evidence`
- `model_calls`
- `output`
- `citation_validation`
- `metrics`
- `errors`

Candidate records should include chunk id, ticker, document id, section, filing date, scores, and excerpt preview.

Vertical-slice note: Task 5 writes chat traces for deterministic fixture retrieval. `candidates`, `keyword_candidates`, `reranked_candidates`, and `final_evidence` are populated from the same keyword-overlap result set; `vector_candidates` and `model_calls` may be empty because vector search and real LLM calls are deferred. Metrics may be limited to counts and simple diagnostics until the evaluation dashboard is implemented.

## Observability Views

The evaluation dashboard should support:

- Run summary.
- Category breakdown.
- Per-question table.
- Failed question filter.
- Link from each question to its trace.

The trace inspector should support:

- Candidate comparison across retrieval stages.
- Final evidence inspection.
- Prompt metadata without exposing secrets.
- Citation validation results.
- Latency and token-cost breakdown.
