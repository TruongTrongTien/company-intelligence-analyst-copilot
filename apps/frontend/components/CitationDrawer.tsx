import type { Citation } from "../lib/types";

type CitationDrawerProps = {
  citation: Citation | null;
  open: boolean;
  onClose: () => void;
};

export function CitationDrawer({ citation, open, onClose }: CitationDrawerProps) {
  return (
    <aside
      className={open ? "panel citation-drawer citation-drawer--open" : "panel citation-drawer"}
      aria-label="Citation drawer"
    >
      <div className="toolbar toolbar--compact">
        <div>
          <h2 className="panel__title">Citation</h2>
          <p className="panel__copy">Inspect the excerpt that backs the selected answer claim.</p>
        </div>

        <button className="button button--ghost" onClick={onClose} type="button">
          Close citation
        </button>
      </div>

      {citation ? (
        <dl className="metadata-list">
          <div>
            <dt>ID</dt>
            <dd>{citation.citation_id}</dd>
          </div>
          <div>
            <dt>Ticker</dt>
            <dd>{citation.ticker}</dd>
          </div>
          <div>
            <dt>Company</dt>
            <dd>{citation.company_name}</dd>
          </div>
          <div>
            <dt>Filing</dt>
            <dd>
              {citation.filing_type} - {citation.filing_date}
            </dd>
          </div>
          <div>
            <dt>Section</dt>
            <dd>{citation.section}</dd>
          </div>
          <div>
            <dt>Excerpt</dt>
            <dd>{citation.excerpt}</dd>
          </div>
          <div>
            <dt>Source</dt>
            <dd>
              <a href={citation.source_url} target="_blank" rel="noreferrer">
                Open SEC source
              </a>
            </dd>
          </div>
          {citation.reranker_score !== undefined ? (
            <div>
              <dt>Reranker score</dt>
              <dd>{citation.reranker_score}</dd>
            </div>
          ) : null}
          {citation.retrieval_score !== undefined ? (
            <div>
              <dt>Retrieval score</dt>
              <dd>{citation.retrieval_score}</dd>
            </div>
          ) : null}
        </dl>
      ) : (
        <div className="empty-state empty-state--tight">
          <p>Select a citation marker to inspect the excerpt and metadata.</p>
        </div>
      )}
    </aside>
  );
}
