# Company Intelligence Analyst Copilot: Project Overview

Important: this page describes the target version 1 product shape. For the current implemented repository boundary, use `docs/technical/implementation-status.md`.

## Purpose

Company Intelligence Analyst Copilot is intended to become a full-stack analyst workspace for researching public companies with cited AI answers over SEC filings and SEC CompanyFacts financial metrics.

The target project demonstrates end-to-end AI engineering skills: public data ingestion, document parsing, RAG, hybrid retrieval, citation-grounded generation, bounded agent workflows, evaluation, observability, and a polished product interface.

## Interview Pitch

This project is a cited AI analyst workspace over public company filings and financial metrics. It lets a user select companies, ask grounded research questions, inspect citations, generate analyst briefs, compare companies, and evaluate retrieval and answer quality.

The system avoids unrestricted web browsing in version 1. It uses reproducible public SEC data so an interviewer can understand and run the demo without private datasets.

## Target User

The primary user is a junior equity research analyst or business analyst who needs to quickly understand public company disclosures.

The user wants to:

- Search across company filings.
- Ask questions that require evidence.
- Compare companies using public disclosures.
- Generate draft research memos.
- Check the sources behind each claim.

## Resume Positioning

After the roadmap is implemented, the project should support resume bullets such as:

- Built a full-stack RAG analyst workspace over SEC filings and CompanyFacts metrics using FastAPI, Next.js, PostgreSQL, and pgvector.
- Implemented hybrid retrieval with metadata filtering, reranking, citation extraction, and insufficient-evidence handling.
- Designed bounded agent workflows for company briefs, risk summaries, year over year risk changes, and multi-company comparison memos.
- Created an evaluation dashboard tracking retrieval hit rate, citation coverage, answer faithfulness, latency, and token cost.

## Core Workflows

### Research Chat

The user selects one or more companies, asks a question, and receives an answer with citations. Each citation links to a document chunk with company, filing type, filing date, section, source URL, and excerpt.

### Company Brief

The user selects one company and generates a one-page brief with business summary, recent performance signals, risks, opportunities, and cited evidence.

### Risk Analysis

The user asks for key risk factors from the latest 10-K, or compares risk-factor language across the latest two 10-K filings.

### Company Comparison

The user selects two or more companies and asks for a structured comparison across dimensions such as AI strategy, cloud growth, margin pressure, supply chain exposure, or regulatory risk.

### Evaluation Review

The user runs a benchmark set and inspects retrieval quality, citation coverage, answer faithfulness, latency, and estimated cost.

## Initial Company Set

Version 1 indexes these companies:

| Ticker | Company |
| --- | --- |
| AAPL | Apple Inc. |
| MSFT | Microsoft Corporation |
| GOOGL | Alphabet Inc. |
| AMZN | Amazon.com, Inc. |
| NVDA | NVIDIA Corporation |
| META | Meta Platforms, Inc. |
| TSLA | Tesla, Inc. |
| AMD | Advanced Micro Devices, Inc. |
| INTC | Intel Corporation |
| ORCL | Oracle Corporation |

## Data Sources

Version 1 uses:

- SEC EDGAR company submissions and filing documents.
- SEC CompanyFacts financial metrics.
- Filing types: 10-K, 10-Q, and selected 8-K filings.

Version 1 excludes:

- Paid news feeds.
- Unrestricted web crawling.
- Earnings-call transcripts.
- Social media.
- Private research reports.

## Success Criteria

The project is successful when:

- The local demo can ingest at least 10 companies.
- The system supports 10-K, 10-Q, and selected 8-K filings.
- The chat interface returns cited answers or an explicit insufficient-evidence response.
- The report workflows generate cited company briefs and comparison memos.
- The evaluation dashboard shows benchmark results for 40 to 60 questions.
- The README explains architecture, retrieval strategy, evaluation, limitations, and demo steps.

## Out Of Scope For Version 1

- Real-time trading signals or investment recommendations.
- Personalized financial advice.
- Private documents or authenticated data sources.
- Production-grade multi-tenant auth and billing.
- Fine-tuning.
- Autonomous web browsing.
- Enterprise access control.

## Design Principles

- Prefer reproducibility over breadth of sources.
- Prefer cited claims over fluent unsupported answers.
- Keep agent behavior bounded by explicit workflows.
- Make evaluation visible in the product, not hidden in notebooks.
- Build a practical analyst workspace rather than a generic chatbot.

## Version 1 Release Boundary

Version 1 is the smallest portfolio release that proves the end-to-end system. It includes ingestion, indexing, grounded chat, one comparison workflow, one report workflow, traces, and evaluation.

Required in version 1:

- Ingest the latest annual filing and latest quarterly filing for each initial company.
- Store CompanyFacts metrics for the initial companies.
- Support cited research chat for one or more selected tickers.
- Support company brief generation and multi-company comparison memo generation.
- Show citations and traces in the UI.
- Run a benchmark set with at least 40 questions.
- Start locally with Docker Compose.

Deferred from version 1:

- Earnings-call transcripts.
- News and press-release ingestion.
- Authentication and multi-user permissions.
- Hosted production deployment.
- Fine-tuning.
- Portfolio or trading recommendations.

## Primary Demo Path

The demo should follow this path:

1. Open the analyst workspace and show indexed companies.
2. Select `NVDA` and ask a risk-factor question.
3. Inspect the cited 10-K evidence.
4. Compare `AMD` and `INTC` on supply-chain or manufacturing risks.
5. Generate a company brief for `MSFT` or `NVDA`.
6. Open the evaluation dashboard and show one benchmark run.
7. Open a trace and explain retrieval, reranking, citations, and model usage.

## Portfolio Evaluation Criteria

An interviewer should be able to see these engineering signals:

| Signal | Where it appears |
| --- | --- |
| Data engineering | SEC ingestion, idempotency, parsing, chunking, metrics normalization. |
| RAG quality | Hybrid retrieval, reranking, citation validation, insufficient-evidence policy. |
| Agent design | Bounded report workflows with explicit steps and trace records. |
| Product thinking | Analyst workspace, citation drawer, report export, evaluation dashboard. |
| Reliability | Tests, deterministic mock providers, trace inspector, failure states. |
| Deployment literacy | Docker Compose local demo with isolated services. |

## Naming Rules

Use the product name `Company Intelligence Analyst Copilot` in documentation and README material. Use `analyst workspace` for the UI. Use `analyst workflow` for bounded report generation. Avoid naming version 1 workflows as autonomous agents in user-facing copy.
