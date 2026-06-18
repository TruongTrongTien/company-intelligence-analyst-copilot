# Demo And Resume Guide

Important: this guide is for the target portfolio demo after more of the roadmap is implemented. The current repo only ships the backend fixture-ingestion slice described in `docs/technical/implementation-status.md`.

## Project One-Liner

Company Intelligence Analyst Copilot is intended to become a full-stack AI analyst workspace that answers company research questions with citations from SEC filings and CompanyFacts metrics.

## Demo Goal

The demo should show that the project is more than a chatbot. It should show ingestion, grounded retrieval, citations, report workflows, evaluation, and observability.

## Recommended Demo Script

### 1. Show Company Coverage

Open the company index.

Explain:

- The system uses public SEC data.
- The initial dataset covers 10 public companies.
- The UI shows filing coverage and ingestion status before research begins.

### 2. Ask A Grounded Question

Ask:

```text
What are NVIDIA's main risks from the latest 10-K?
```

Show:

- Answer with citation markers.
- Citation drawer.
- Filing type, filing date, section, excerpt, and source URL.

Explain:

- Retrieval uses metadata filters, keyword search, vector search, and reranking.
- The answer generator can only use retrieved evidence.

### 3. Ask A Comparison Question

Ask:

```text
Compare AMD and Intel risks related to manufacturing capacity and supply constraints.
```

Show:

- Evidence separated by company.
- Comparison response with citations.
- Any insufficient-evidence markers if one side lacks support.

Explain:

- Multi-company questions need evidence diversity, not just top global similarity.

### 4. Generate A Company Brief

Generate a brief for Microsoft or NVIDIA.

Show:

- Business summary.
- Financial signals.
- Key risks.
- Opportunities or strategic priorities.
- Citation list.
- Markdown export.

Explain:

- The report workflow is bounded and traceable.
- Agents orchestrate fixed retrieval and writing steps.

### 5. Show Evaluation Dashboard

Open the evaluation dashboard.

Show:

- Retrieval hit rate.
- Citation coverage.
- Faithfulness score.
- Insufficient-evidence correctness.
- Latency and cost.
- Per-question trace links.

Explain:

- Evaluation is part of the product, not a separate notebook.
- The benchmark includes factual lookup, risk analysis, financial metric, comparison, and insufficient-evidence questions.

### 6. Show Trace Inspector

Open a trace from a chat or evaluation result.

Show:

- Filters.
- Keyword candidates.
- Vector candidates.
- Reranked chunks.
- Final evidence.
- Generated answer.
- Citation validation result.

Explain:

- Traces make failures debuggable.
- Observability helps tune retrieval and prompts.

## Resume Bullets

Use bullets like these after implementation:

- Built a full-stack company intelligence copilot over SEC filings and CompanyFacts metrics using FastAPI, Next.js, PostgreSQL, and pgvector.
- Implemented hybrid RAG with full-text search, vector retrieval, metadata filtering, reranking, citation validation, and insufficient-evidence responses.
- Designed bounded analyst workflows for company briefs, risk summaries, year over year risk changes, and multi-company comparison memos.
- Created an evaluation dashboard measuring retrieval hit rate, citation coverage, faithfulness, latency, and estimated model cost.
- Added trace logging for retrieved chunks, reranker scores, prompts, citations, model usage, and generated outputs.

## Interview Talking Points

### Why SEC data?

SEC filings are public, reproducible, rich in business information, and easy for interviewers to understand. They also force the system to handle long documents, metadata, financial concepts, and citations.

### Why not news or transcripts in version 1?

News and free transcript sources are less stable and add scraping complexity. Version 1 focuses on reliable public filings and metrics so the engineering work centers on ingestion, retrieval, citations, and evaluation.

### Why hybrid retrieval?

Company research questions often contain exact terms such as filing sections, accounting concepts, and company names. Vector retrieval helps with semantic questions, while full-text search helps with exact terms. Combining both improves robustness.

### Why pgvector?

Supabase Postgres with pgvector keeps relational data, metadata filters, full-text search, vectors, traces, and evaluation results in one managed stack. It is easier to run and explain than adding a separate vector database for version 1.

### What makes this agentic?

The system uses bounded analyst workflows. The workflow plans retrieval tasks, selects evidence, writes structured report sections, validates citations, and stores traces. It does not browse freely or make investment decisions.

### How do you handle hallucination?

The system restricts generation to retrieved evidence, validates citation ids, stores traces, and returns insufficient-evidence responses when support is weak or missing.

### How do you evaluate it?

The benchmark includes 40 to 60 questions across factual lookup, risk analysis, financial metrics, company comparison, and insufficient-evidence cases. Metrics cover retrieval hit rate, citation coverage, faithfulness, latency, and cost.

## Known Limitations To Discuss Honestly

- SEC filings are periodic and do not capture real-time market events.
- CompanyFacts metrics require normalization and careful concept selection.
- RAG faithfulness scoring is imperfect and should be reviewed with traces.
- The system does not provide investment advice.
- Version 1 does not include authentication, billing, or enterprise permissions.
- Earnings-call transcripts and news are excluded until the core system is stable.

## Strong Project Narrative

Use this narrative in interviews:

1. I chose a data source that is public, useful, and reproducible.
2. I built ingestion and indexing before building the chat UI.
3. I used hybrid retrieval because financial research needs both semantic and exact matching.
4. I required citations and insufficient-evidence behavior to reduce unsupported answers.
5. I added evaluation and traces so quality can be measured and debugged.
6. I wrapped it in a full-stack analyst workspace so the system feels like a product, not a notebook.

## Demo Acceptance Criteria

The demo is ready when:

- The user can show indexed company coverage.
- At least one risk question returns cited evidence.
- At least one comparison question returns company-specific evidence.
- At least one company brief is generated with citations.
- At least one benchmark run appears in the evaluation dashboard.
- At least one trace shows retrieval and generation internals.

## Five-Minute Interview Demo

Use this sequence when time is limited:

1. Show the company index and explain public SEC data coverage.
2. Ask one risk question for `NVDA`.
3. Open one citation and show filing metadata.
4. Open the trace and show retrieval stages.
5. Show the evaluation dashboard with benchmark metrics.

Keep the explanation focused on engineering choices: reproducible data, hybrid retrieval, citations, bounded workflows, and evaluation.

## Ten-Minute Interview Demo

Use this sequence when the interviewer wants more depth:

1. Start with the five-minute demo.
2. Generate a company brief.
3. Compare `AMD` and `INTC`.
4. Explain why comparison retrieval must preserve company diversity.
5. Open a failed or partial evaluation item and explain how traces guide improvement.

## Resume Project Description

Use this short description in a resume or portfolio page after the cited chat, trace, and evaluation features ship:

Company Intelligence Analyst Copilot is a full-stack RAG application that helps analysts research public companies using SEC filings and CompanyFacts metrics. It supports cited chat, bounded analyst report workflows, hybrid retrieval with reranking, evaluation dashboards, and trace inspection.

## Repository README Outline

The README should include:

- What the project does.
- Why SEC data was chosen.
- Architecture diagram.
- Local setup.
- Environment variables.
- Data ingestion walkthrough.
- Research chat walkthrough.
- Report workflow walkthrough.
- Evaluation walkthrough.
- Known limitations.
- Resume and interview notes.

## Claims To Avoid

Do not claim:

- The system predicts stock performance.
- The system gives investment advice.
- Evaluation proves financial correctness.
- SEC data is real-time.
- LLM-as-judge scoring is perfectly objective.

Do claim:

- The system grounds answers in indexed public filings and metrics.
- The system validates citation ids against retrieved evidence.
- The system exposes traces so failures can be debugged.
- The system uses a bounded workflow for report generation.
