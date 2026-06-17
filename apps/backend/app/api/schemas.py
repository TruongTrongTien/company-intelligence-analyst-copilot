from __future__ import annotations

from datetime import date, datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class OrmSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class HealthResponse(BaseModel):
    status: str
    database: str
    version: str


class IngestCompanyRequest(BaseModel):
    ticker: str
    filing_types: list[str]
    start_date: date | None = None
    end_date: date | None = None


class IngestionJobResponse(BaseModel):
    job_id: UUID
    ticker: str
    status: str
    documents_fetched: int
    documents_parsed: int
    chunks_indexed: int
    metrics_stored: int
    errors: list[dict[str, Any]]


class CompanyCoverageResponse(BaseModel):
    ticker: str
    name: str
    cik: str
    document_count: int
    chunk_count: int
    metric_count: int
    latest_filing_date: date | None = None
    last_successful_ingestion_at: datetime | None = None
    ingestion_status: str | None = None


class ChatFilters(BaseModel):
    filing_types: list[str] = Field(default_factory=list)
    sections: list[str] = Field(default_factory=list)


class ChatRequest(BaseModel):
    question: str
    tickers: list[str]
    filters: ChatFilters = Field(default_factory=ChatFilters)


class CitationResponse(BaseModel):
    citation_id: str
    chunk_id: UUID
    ticker: str
    company_name: str
    filing_type: str
    filing_date: date
    section: str
    source_url: str
    excerpt: str


class ChatResponse(BaseModel):
    answer_type: str
    answer: str
    citations: list[CitationResponse]
    trace_id: UUID


class CompanyRead(OrmSchema):
    id: UUID
    ticker: str
    name: str
    cik: str
    created_at: datetime
    updated_at: datetime


class DocumentRead(OrmSchema):
    id: UUID
    company_id: UUID
    accession_number: str
    form_type: str
    filing_date: date
    period_end_date: date | None = None
    source_url: str
    title: str
    raw_storage_path: str | None = None
    text_hash: str
    parse_status: str
    parse_warnings: list[dict[str, Any]]
    created_at: datetime
    updated_at: datetime


class DocumentChunkRead(OrmSchema):
    id: UUID
    document_id: UUID
    company_id: UUID
    chunk_index: int
    section: str
    text: str
    token_count: int
    source_url: str
    embedding_model: str | None = None
    embedding_status: str
    created_at: datetime


class IngestionJobRead(OrmSchema):
    id: UUID
    ticker: str
    company_id: UUID | None = None
    status: str
    filing_types: list[str]
    start_date: date | None = None
    end_date: date | None = None
    documents_fetched: int
    documents_parsed: int
    chunks_indexed: int
    metrics_stored: int
    errors: list[dict[str, Any]]
    created_at: datetime
    updated_at: datetime


class RetrievalTraceRead(OrmSchema):
    id: UUID
    trace_type: str
    chat_session_id: UUID | None = None
    input: dict[str, Any]
    filters: dict[str, Any]
    candidates: list[dict[str, Any]]
    keyword_candidates: list[dict[str, Any]]
    vector_candidates: list[dict[str, Any]]
    reranked_candidates: list[dict[str, Any]]
    final_evidence: list[dict[str, Any]]
    model_calls: list[dict[str, Any]]
    output: dict[str, Any] | None = None
    citation_validation: dict[str, Any]
    metrics: dict[str, Any]
    errors: list[dict[str, Any]]
    created_at: datetime


class ChatSessionRead(OrmSchema):
    id: UUID
    title: str | None = None
    created_at: datetime
    updated_at: datetime


class ChatMessageRead(OrmSchema):
    id: UUID
    session_id: UUID
    role: str
    content: str
    answer_type: str | None = None
    selected_tickers: list[str]
    citation_payload: list[dict[str, Any]]
    trace_id: UUID | None = None
    created_at: datetime


class CitationRead(OrmSchema):
    id: UUID
    citation_label: str
    chat_message_id: UUID | None = None
    report_id: UUID | None = None
    document_id: UUID | None = None
    chunk_id: UUID | None = None
    ticker: str
    filing_type: str
    filing_date: date
    section: str | None = None
    source_url: str
    excerpt: str
    display_order: int
    created_at: datetime
