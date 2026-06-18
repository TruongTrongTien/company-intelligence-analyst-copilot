import { render, screen } from "@testing-library/react";
import { CompanyTable } from "./CompanyTable";

test("renders company coverage", () => {
  render(
    <CompanyTable
      companies={[
        {
          ticker: "NVDA",
          name: "NVIDIA Corporation",
          cik: "0001045810",
          document_count: 1,
          chunk_count: 3,
          metric_count: 0,
          latest_filing_date: "2025-02-26",
          last_successful_ingestion_at: "2026-06-16T00:00:00Z",
          ingestion_status: "succeeded",
        },
      ]}
    />,
  );

  expect(screen.getByText("NVDA")).toBeInTheDocument();
  expect(screen.getByText("NVIDIA Corporation")).toBeInTheDocument();
  expect(screen.getByText("succeeded")).toBeInTheDocument();
});
