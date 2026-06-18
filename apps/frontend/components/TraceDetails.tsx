import type { TraceDetails as TraceDetailsData } from "../lib/types";

type TraceDetailsProps = {
  trace: TraceDetailsData;
};

function renderList(values: string[] | undefined): string {
  return values && values.length > 0 ? values.join(", ") : "None";
}

export function TraceDetails({ trace }: TraceDetailsProps) {
  return (
    <div className="trace-layout">
      <section className="panel">
        <h2 className="panel__title">Trace input</h2>
        <dl className="metadata-list">
          <div>
            <dt>Question</dt>
            <dd>{trace.input.question ?? "Not provided"}</dd>
          </div>
          <div>
            <dt>Tickers</dt>
            <dd>{renderList(trace.input.tickers)}</dd>
          </div>
          <div>
            <dt>Filing types</dt>
            <dd>{renderList(trace.filters.filing_types)}</dd>
          </div>
          <div>
            <dt>Sections</dt>
            <dd>{renderList(trace.filters.sections)}</dd>
          </div>
        </dl>
      </section>

      <section className="panel">
        <h2 className="panel__title">Final evidence</h2>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th scope="col">Citation</th>
                <th scope="col">Section</th>
                <th scope="col">Excerpt</th>
              </tr>
            </thead>
            <tbody>
              {trace.final_evidence.map((evidence, index) => (
                <tr key={evidence.chunk_id ?? `${evidence.citation_id}-${index}`}>
                  <td>{evidence.citation_id}</td>
                  <td>{evidence.section}</td>
                  <td>{evidence.text}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="panel">
        <h2 className="panel__title">Generated answer</h2>
        <p className="trace-link">Answer type: {trace.output?.answer_type ?? "unknown"}</p>
        <p>{trace.output?.answer ?? "No answer payload was stored."}</p>
        <p className="trace-link">
          Citation validation: {trace.citation_validation.valid ? "valid" : "invalid"}
        </p>
        {trace.citation_validation.invalid_ids?.length ? (
          <p className="feedback feedback--warning">
            Invalid ids: {trace.citation_validation.invalid_ids.join(", ")}
          </p>
        ) : null}
      </section>

      <section className="panel">
        <h2 className="panel__title">Metrics</h2>
        <dl className="metadata-list">
          {Object.entries(trace.metrics).map(([key, value]) => (
            <div key={key}>
              <dt>{key}</dt>
              <dd>{String(value)}</dd>
            </div>
          ))}
        </dl>
        <p className="panel__copy">
          Latency and cost estimates appear here automatically if later trace payloads provide them.
        </p>
      </section>
    </div>
  );
}
