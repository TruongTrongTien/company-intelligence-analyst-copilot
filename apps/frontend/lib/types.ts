export type CompanyCoverage = {
  ticker: string;
  name: string;
  cik: string;
  document_count: number;
  chunk_count: number;
  metric_count: number;
  latest_filing_date: string | null;
  last_successful_ingestion_at: string | null;
  ingestion_status: string | null;
};

export type Citation = {
  citation_id: string;
  chunk_id: string;
  ticker: string;
  company_name: string;
  filing_type: string;
  filing_date: string;
  section: string;
  source_url: string;
  excerpt: string;
  retrieval_score?: number;
  reranker_score?: number;
};

export type ChatResponse = {
  answer_type: "grounded_answer" | "insufficient_evidence" | string;
  answer: string;
  citations: Citation[];
  trace_id: string;
};

export type TraceEvidence = {
  citation_id: string;
  chunk_id?: string;
  ticker: string;
  company_name: string;
  filing_type: string;
  filing_date: string;
  section: string;
  source_url: string;
  text: string;
};

export type TraceDetails = {
  id?: string;
  trace_type: string;
  input: {
    question?: string;
    tickers?: string[];
  };
  filters: {
    filing_types?: string[];
    sections?: string[];
  };
  candidates: TraceEvidence[];
  keyword_candidates: TraceEvidence[];
  vector_candidates: TraceEvidence[];
  reranked_candidates: TraceEvidence[];
  final_evidence: TraceEvidence[];
  model_calls?: Array<Record<string, unknown>>;
  output: {
    answer_type?: string;
    answer?: string;
    citations?: Citation[];
  } | null;
  citation_validation: {
    valid?: boolean;
    invalid_ids?: string[];
  };
  metrics: Record<string, boolean | number | string | null>;
  errors: Array<{
    code?: string;
    message?: string;
  }>;
  created_at: string;
};

export type IngestCompanyRequest = {
  ticker: string;
  filing_types: string[];
  start_date: string;
  end_date: string;
};
