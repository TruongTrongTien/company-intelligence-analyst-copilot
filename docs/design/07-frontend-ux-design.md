# Frontend UX Design

## Goal

The frontend should feel like a practical analyst workspace. It should help the user research, verify, and generate cited outputs without hiding the evidence trail.

## UX Principles

- Show document coverage before asking the user to trust answers.
- Keep citations visible near generated claims.
- Make filters obvious and reversible.
- Prefer dense, scannable layouts over marketing-style pages.
- Treat evaluation and traces as product features, not developer-only tools.

## App Navigation

Primary navigation:

- Companies
- Research
- Reports
- Evaluations
- Traces

## View 1: Company Index

Purpose: show what data is available.

Main elements:

- Company table.
- Search by ticker or name.
- Ingestion status badges.
- Document coverage columns for 10-K, 10-Q, and 8-K.
- Latest filing date.
- Metric count.
- Ingest or refresh action.

Empty state:

- Show the initial 10-company list with an action to start ingestion.

## View 2: Ingestion Status

Purpose: make data readiness visible.

Main elements:

- Job timeline.
- Current state.
- Documents fetched.
- Documents parsed.
- Chunks indexed.
- Metrics stored.
- Error list with recoverable messages.

The UI should make partial ingestion clear. A partially indexed company can still be used, but the research page should display a coverage warning.

## View 3: Research Chat

Purpose: ask cited questions over selected companies.

Layout:

- Left panel: company and document filters.
- Center panel: conversation.
- Right panel: citation drawer.

Filters:

- Tickers.
- Filing types.
- Date range.
- Sections.

Answer display:

- Answer type: grounded answer or insufficient evidence.
- Cited claims with citation markers.
- Suggested follow-up questions.
- Trace id link.

Citation drawer:

- Citation id.
- Ticker.
- Company name.
- Filing type.
- Filing date.
- Section.
- Excerpt.
- Source URL.
- Retrieval score and reranker score when available.

## View 4: Report Generator

Purpose: generate reusable analyst outputs.

Report types:

- Company brief.
- Risk summary.
- Year over year risk change.
- Multi-company comparison memo.

Main elements:

- Report type selector.
- Company selector.
- Date range.
- Focus dimensions.
- Generate action.
- Markdown preview.
- Citation list.
- Export Markdown action.

## View 5: Comparison Workspace

Purpose: compare companies across evidence-backed dimensions.

Main elements:

- Multi-company selector.
- Dimension selector.
- Comparison table.
- Evidence drawer per row.
- Insufficient-evidence markers for missing sources.

Default dimensions:

- Business model.
- Revenue drivers.
- Risk factors.
- AI strategy signals.
- Recent financial signals.

## View 6: Evaluation Dashboard

Purpose: show RAG quality and reliability.

Main elements:

- Evaluation run list.
- Aggregate metrics cards.
- Category breakdown.
- Per-question results table.
- Failed question inspection.
- Trace link for each question.

Metrics:

- Retrieval hit rate.
- Citation coverage.
- Faithfulness score.
- Insufficient-evidence correctness.
- Median latency.
- Estimated cost.

## View 7: Trace Inspector

Purpose: explain how a response was produced.

Main elements:

- User question.
- Filters.
- Keyword candidates.
- Vector candidates.
- Reranked chunks.
- Final evidence pack.
- Generated answer.
- Citation validation result.
- Latency and token usage.

## Visual Style

Use a restrained analyst-tool style:

- High contrast text.
- Compact tables.
- Clear panels.
- Status badges.
- Minimal decoration.
- Icons for actions such as refresh, inspect, export, and copy.

Avoid:

- Landing-page hero sections.
- Decorative cards inside cards.
- Chat-only layout that hides data coverage.
- Oversized typography in work surfaces.

## Frontend Acceptance Criteria

- The first screen is the company index or analyst workspace, not a marketing landing page.
- The user can move from company coverage to research chat to citation inspection.
- Reports show citations beside the generated Markdown.
- Evaluation results link to traces.
- Insufficient-evidence responses are visually distinct from grounded answers.

## Route Structure

Use these frontend routes:

| Route | Purpose |
| --- | --- |
| `/` | Redirect to `/companies` or render company index directly. |
| `/companies` | Company coverage and ingestion actions. |
| `/research` | Research chat and citation drawer. |
| `/reports` | Report generation workspace. |
| `/compare` | Multi-company comparison workspace. |
| `/evaluations` | Evaluation runs and metric dashboard. |
| `/traces/[traceId]` | Trace inspector. |

## Shared UI States

Every data-loading view should support:

| State | Required UI behavior |
| --- | --- |
| Empty | Explain what data is missing and provide the next action. |
| Loading | Show skeletons or compact progress indicators without layout shift. |
| Success | Show data and primary action. |
| Partial | Show usable data plus warning details. |
| Error | Show recoverable message and retry action when applicable. |

## Citation Drawer Behavior

The citation drawer opens when the user selects a citation marker. It should:

- Highlight the selected citation.
- Show citation metadata first.
- Show excerpt below metadata.
- Link to the SEC source URL.
- Show retrieval and reranker scores when available.
- Preserve the user's scroll position in the answer.

## Research Chat Layout Details

The research page uses a three-region layout on desktop:

- Filter sidebar: selected tickers, filing types, date range, section filters.
- Conversation area: question input, answer cards, insufficient-evidence cards.
- Citation drawer: selected citation and evidence metadata.

On mobile, filters and citations collapse into drawers. The answer remains the primary content.

## Frontend Data Contract

The frontend should treat backend response types as stable contracts:

- Do not infer grounded status from citation count alone. Use `answer_type`.
- Do not hide insufficient-evidence responses.
- Do not render report sections without their status.
- Show trace ids for chat, reports, and evaluation results.

## Accessibility Requirements

- Keyboard users can open and close the citation drawer.
- Citation markers have accessible labels.
- Error and partial states use text, not color alone.
- Tables have visible headers.
- Long excerpts are readable without horizontal scrolling.
