# Product Requirements

## Product Goal

Company Intelligence Analyst Copilot helps analysts research public companies through cited answers, report generation, and measurable RAG quality over SEC filings and CompanyFacts metrics.

## Primary Persona

### Junior Research Analyst

The analyst needs to understand a company quickly before writing a memo, joining a meeting, or comparing peers. The analyst trusts the system only when claims are linked to source evidence.

Needs:

- Fast company lookup.
- Clear document coverage.
- Cited answers.
- Reusable report drafts.
- Evidence inspection.
- Confidence that unsupported questions are not answered as facts.

## Secondary Persona

### AI Engineering Interviewer

The interviewer reviews the project to assess engineering judgment. The interviewer wants to see clear scope, reliable data ingestion, retrieval design, evaluation, observability, and a product workflow that is easy to demo.

## User Stories

| ID | User story | Acceptance criteria |
| --- | --- | --- |
| PRD-1 | As an analyst, I can see which companies are indexed. | The company index shows ticker, company name, CIK, document count, latest filing date, and ingestion status. |
| PRD-2 | As an analyst, I can ingest a company. | The user can submit a ticker and document filters, then see a job status with success, failure, and counts. |
| PRD-3 | As an analyst, I can ask a company-specific question. | The response includes an answer, citations, and a trace id. |
| PRD-4 | As an analyst, I can ask a comparison question. | The response supports multiple tickers and separates evidence by company. |
| PRD-5 | As an analyst, I can inspect a citation. | The UI shows document title, ticker, filing type, filing date, section, source URL, and excerpt. |
| PRD-6 | As an analyst, I can generate a company brief. | The report includes cited sections for business summary, financial signals, risks, opportunities, and recent events. |
| PRD-7 | As an analyst, I can generate a comparison memo. | The memo compares selected companies across explicit dimensions and cites all material claims. |
| PRD-8 | As an analyst, I can view evaluation results. | The dashboard shows retrieval hit rate, citation coverage, faithfulness score, latency, and estimated cost. |
| PRD-9 | As an interviewer, I can run the demo locally. | Docker Compose starts frontend, backend, worker, and database services. |

## Functional Requirements

### Company Index

- Show the initial company set: AAPL, MSFT, GOOGL, AMZN, NVDA, META, TSLA, AMD, INTC, ORCL.
- Show document coverage by filing type.
- Show latest available filing date per company.
- Show ingestion job state: queued, running, succeeded, failed, or partial.

### Ingestion

- Accept a ticker, filing types, and date range.
- Resolve ticker to CIK.
- Fetch SEC submissions and filing documents.
- Fetch CompanyFacts metrics.
- Normalize text, metadata, and metrics.
- Persist ingestion errors with recoverable messages.

### Research Chat

- Accept question, selected tickers, and optional filters.
- Use hybrid retrieval and reranking.
- Generate answers only from retrieved evidence.
- Return insufficient-evidence responses when sources do not support an answer.
- Return citations for each supported claim.

### Citation Inspection

- Display citation metadata.
- Display the cited excerpt.
- Link to SEC source URL.
- Show retrieval score and reranker score when available.

### Reports

- Generate company briefs.
- Generate risk summaries.
- Generate year over year risk change summaries.
- Generate multi-company comparison memos.
- Export reports as Markdown.

### Evaluation

- Run a benchmark set of 40 to 60 questions.
- Include factual lookup, risk analysis, financial metric, and company comparison questions.
- Store each evaluation run.
- Show aggregate and per-question results.

## Nonfunctional Requirements

| Area | Requirement |
| --- | --- |
| Reproducibility | The demo uses public SEC data and documents the SEC user-agent requirement. |
| Traceability | Every chat response and report stores retrieved chunks, selected citations, latency, and cost estimate. |
| Reliability | Ingestion jobs can fail partially without corrupting existing indexed data. |
| Explainability | The UI shows source evidence beside generated answers. |
| Portability | The LLM provider uses an OpenAI-compatible adapter. |
| Maintainability | Backend modules separate ingestion, indexing, retrieval, generation, reports, evaluation, and API routing. |

## Out Of Scope

- Investment recommendations.
- Real-time market data.
- Private company intelligence.
- User authentication.
- Payment or billing systems.
- Production compliance certification.

## Product Acceptance Criteria

The product design is satisfied when the implemented application can:

1. Ingest the initial 10 companies from SEC sources.
2. Index 10-K, 10-Q, and selected 8-K filings.
3. Answer grounded questions with citations.
4. Refuse unsupported questions with an explicit insufficient-evidence response.
5. Generate cited company briefs and comparison memos.
6. Run and display at least one benchmark evaluation.
7. Start locally with Docker Compose.

## Feature Priority

| Priority | Feature | Reason |
| --- | --- | --- |
| P0 | Company index and ingestion status | The user must know what data is available before asking questions. |
| P0 | SEC filing and CompanyFacts ingestion | This is the primary data foundation. |
| P0 | Grounded chat with citations | This is the core user workflow and main RAG demonstration. |
| P0 | Citation drawer | This proves claims can be inspected. |
| P0 | Retrieval traces | This makes failures debuggable and interviewable. |
| P1 | Company brief workflow | This shows bounded report generation. |
| P1 | Multi-company comparison memo | This shows evidence diversity across companies. |
| P1 | Evaluation dashboard | This shows measurable RAG quality. |
| P2 | Risk-change report | This is valuable but can follow the first report workflows. |
| P2 | Markdown export | Useful for demo polish but not required for first vertical slice. |

## Detailed User Flows

### Flow 1: Ingest A Company

1. User opens the company index.
2. User selects a company that is not indexed or has stale data.
3. User starts ingestion with default filing types: 10-K, 10-Q, and selected 8-K.
4. UI shows job state, counts, and errors.
5. When the job completes, the company row shows updated document, chunk, metric, and latest filing counts.

Success state:

- Job status is `succeeded` or `partial`.
- At least one document and one chunk are available.
- Partial jobs show which documents failed.

### Flow 2: Ask A Grounded Question

1. User selects one or more tickers.
2. User enters a research question.
3. Backend retrieves, reranks, and assembles evidence.
4. Backend returns a grounded answer or insufficient-evidence result.
5. UI displays answer, citations, and trace link.

Success state:

- Grounded answers include one or more citations.
- Unsupported answers use `answer_type: insufficient_evidence`.

### Flow 3: Generate A Report

1. User selects report type.
2. User selects companies and optional focus areas.
3. Backend runs the bounded analyst workflow.
4. UI displays Markdown output and citations.
5. User can inspect citations and trace.

Success state:

- Each section includes citations or an insufficient-evidence marker.
- The stored report links to its trace.

## Release Acceptance Matrix

| Release | Required capabilities |
| --- | --- |
| Vertical slice | One company ingested, one cited chat answer, citation drawer, basic trace. |
| Portfolio v1 | Ten companies, chat, reports, comparison, eval dashboard, Docker demo. |
| Post-v1 | News, transcripts, auth, hosted deployment, additional report templates. |
