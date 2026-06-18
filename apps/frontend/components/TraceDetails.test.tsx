import { render, screen } from "@testing-library/react";
import { TraceDetails } from "./TraceDetails";

test("renders trace stages, answer, and validation state", () => {
  render(
    <TraceDetails
      trace={{
        id: "trace-1",
        trace_type: "chat",
        input: {
          question: "What are NVIDIA's main risks from the latest 10-K?",
          tickers: ["NVDA"],
        },
        filters: {
          filing_types: ["10-K"],
          sections: ["Risk Factors"],
        },
        candidates: [],
        keyword_candidates: [],
        vector_candidates: [],
        reranked_candidates: [],
        final_evidence: [
          {
            citation_id: "C1",
            ticker: "NVDA",
            company_name: "NVIDIA Corporation",
            filing_type: "10-K",
            filing_date: "2025-02-26",
            section: "Risk Factors",
            source_url: "https://www.sec.gov/fixture",
            text: "We depend on third parties for manufacturing.",
          },
        ],
        model_calls: [],
        output: {
          answer_type: "grounded_answer",
          answer: "NVIDIA describes risks related to supply constraints.",
        },
        citation_validation: {
          valid: true,
        },
        metrics: {
          candidate_count: 2,
          latency_ms: 12,
        },
        errors: [],
        created_at: "2026-06-16T00:00:00Z",
      }}
    />,
  );

  expect(screen.getByText(/main risks/i)).toBeInTheDocument();
  expect(screen.getByText(/grounded_answer/i)).toBeInTheDocument();
  expect(screen.getByText(/supply constraints/i)).toBeInTheDocument();
  expect(screen.getByText(/valid/i)).toBeInTheDocument();
  expect(screen.getByText(/latency_ms/i)).toBeInTheDocument();
  expect(screen.getByText("C1")).toBeInTheDocument();
});
