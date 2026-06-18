import { render, screen } from "@testing-library/react";
import { ResearchChat } from "./ResearchChat";

test("renders grounded answer and citation marker", () => {
  render(
    <ResearchChat
      initialAnswer={{
        answer_type: "grounded_answer",
        answer:
          "NVIDIA describes risks related to supply constraints, demand volatility, competition, and regulatory limits on advanced chips.",
        citations: [
          {
            citation_id: "C1",
            chunk_id: "chunk-1",
            ticker: "NVDA",
            company_name: "NVIDIA Corporation",
            filing_type: "10-K",
            filing_date: "2025-02-26",
            section: "Risk Factors",
            source_url: "https://www.sec.gov/fixture",
            excerpt: "We depend on third parties for manufacturing.",
          },
        ],
        trace_id: "trace-1",
      }}
    />,
  );

  expect(screen.getByText(/supply constraints/i)).toBeInTheDocument();
  expect(screen.getByText("C1")).toBeInTheDocument();
  expect(screen.getByText(/trace-1/i)).toBeInTheDocument();
});
