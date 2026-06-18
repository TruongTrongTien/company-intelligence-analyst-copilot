import { fireEvent, render, screen } from "@testing-library/react";
import { CitationDrawer } from "./CitationDrawer";

test("renders selected citation metadata and closes on request", () => {
  const handleClose = vi.fn();

  render(
    <CitationDrawer
      citation={{
        citation_id: "C1",
        chunk_id: "chunk-1",
        ticker: "NVDA",
        company_name: "NVIDIA Corporation",
        filing_type: "10-K",
        filing_date: "2025-02-26",
        section: "Risk Factors",
        source_url: "https://www.sec.gov/fixture",
        excerpt: "We depend on third parties for manufacturing.",
        reranker_score: 0.92,
      }}
      open
      onClose={handleClose}
    />,
  );

  expect(screen.getByText("NVIDIA Corporation")).toBeInTheDocument();
  expect(screen.getByText(/risk factors/i)).toBeInTheDocument();
  expect(screen.getByText(/manufacturing/i)).toBeInTheDocument();
  expect(screen.getByRole("link", { name: /open sec source/i })).toHaveAttribute(
    "href",
    "https://www.sec.gov/fixture",
  );

  fireEvent.click(screen.getByRole("button", { name: /close citation/i }));

  expect(handleClose).toHaveBeenCalledTimes(1);
});
