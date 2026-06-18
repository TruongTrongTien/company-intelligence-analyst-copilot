"use client";

import { useState } from "react";

import { getCompanies, ingestCompany } from "../lib/api";
import type { CompanyCoverage } from "../lib/types";

type CompanyTableProps = {
  companies: CompanyCoverage[];
  initialError?: string | null;
};

function formatValue(value: string | null): string {
  return value ?? "Not indexed";
}

export function CompanyTable({ companies, initialError = null }: CompanyTableProps) {
  const [rows, setRows] = useState(companies);
  const [feedback, setFeedback] = useState<string | null>(initialError);
  const [isLoading, setIsLoading] = useState(false);

  async function handleIngest() {
    setFeedback(null);
    setIsLoading(true);

    try {
      await ingestCompany();
      const refreshed = await getCompanies();
      setRows(refreshed);
      setFeedback("NVDA fixture ingested and coverage refreshed.");
    } catch (error) {
      setFeedback(error instanceof Error ? error.message : "Unable to ingest the NVDA fixture.");
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <section className="panel">
      <div className="toolbar">
        <div>
          <h2 className="panel__title">Company coverage</h2>
          <p className="panel__copy">
            Seed the fixture once, then confirm filing coverage before opening research chat.
          </p>
        </div>

        <button className="button button--primary" onClick={handleIngest} disabled={isLoading}>
          {isLoading ? "Ingesting fixture..." : "Ingest NVDA fixture"}
        </button>
      </div>

      {feedback ? (
        <p className={rows.length > 0 ? "feedback" : "feedback feedback--warning"}>{feedback}</p>
      ) : null}

      {rows.length === 0 ? (
        <div className="empty-state">
          <p>No filings are indexed yet.</p>
          <p>Run the NVDA fixture ingestion to populate the initial analyst workspace.</p>
        </div>
      ) : (
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th scope="col">Ticker</th>
                <th scope="col">Company</th>
                <th scope="col">CIK</th>
                <th scope="col">Documents</th>
                <th scope="col">Chunks</th>
                <th scope="col">Metrics</th>
                <th scope="col">Latest filing</th>
                <th scope="col">Last ingestion</th>
                <th scope="col">Status</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((company) => (
                <tr key={company.ticker}>
                  <td>{company.ticker}</td>
                  <td>{company.name}</td>
                  <td>{company.cik}</td>
                  <td>{company.document_count}</td>
                  <td>{company.chunk_count}</td>
                  <td>{company.metric_count}</td>
                  <td>{formatValue(company.latest_filing_date)}</td>
                  <td>{formatValue(company.last_successful_ingestion_at)}</td>
                  <td>
                    <span className="status-pill">{company.ingestion_status ?? "pending"}</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
