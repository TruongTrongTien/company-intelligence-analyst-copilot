from __future__ import annotations

from datetime import date, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.db.models import Company, Document, DocumentChunk, IngestionJob, RetrievalTrace


class CompanyRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def upsert_company(self, *, ticker: str, name: str, cik: str) -> Company:
        normalized_ticker = ticker.upper()
        company = self.session.scalar(
            select(Company).where(Company.ticker == normalized_ticker)
        )
        if company is None:
            company = Company(ticker=normalized_ticker, name=name, cik=cik)
            self.session.add(company)
        else:
            company.name = name
            company.cik = cik
        self.session.flush()
        return company


class DocumentRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def upsert_document(
        self,
        *,
        company_id: UUID,
        accession_number: str,
        form_type: str,
        filing_date: date | None,
        source_url: str,
        title: str | None = None,
        text_hash: str | None = None,
        parse_status: str = "pending",
        period_end_date: date | None = None,
        raw_storage_path: str | None = None,
        parse_warnings: list[dict[str, Any]] | None = None,
    ) -> Document:
        document = self.session.scalar(
            select(Document).where(
                Document.company_id == company_id,
                Document.accession_number == accession_number,
            )
        )
        values = {
            "company_id": company_id,
            "form_type": form_type,
            "filing_date": filing_date,
            "period_end_date": period_end_date,
            "source_url": source_url,
            "title": title or accession_number,
            "raw_storage_path": raw_storage_path,
            "text_hash": text_hash or accession_number,
            "parse_status": parse_status,
            "parse_warnings": parse_warnings or [],
        }
        if document is None:
            document = Document(accession_number=accession_number, **values)
            self.session.add(document)
        else:
            for key, value in values.items():
                setattr(document, key, value)
        self.session.flush()
        return document


class ChunkRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def replace_chunks(
        self,
        *,
        document_id: UUID,
        company_id: UUID,
        chunks: list[dict[str, Any]],
    ) -> list[DocumentChunk]:
        self.session.execute(
            delete(DocumentChunk).where(DocumentChunk.document_id == document_id)
        )
        created_chunks = [
            DocumentChunk(
                document_id=document_id,
                company_id=company_id,
                chunk_index=chunk["chunk_index"],
                section=chunk["section"],
                text=chunk["text"],
                token_count=chunk["token_count"],
                source_url=chunk["source_url"],
                page_number=chunk.get("page_number"),
                char_start=chunk.get("char_start"),
                char_end=chunk.get("char_end"),
                embedding_model=chunk.get("embedding_model"),
                embedding_status=chunk.get("embedding_status", "succeeded"),
            )
            for chunk in chunks
        ]
        self.session.add_all(created_chunks)
        self.session.flush()
        return created_chunks


class IngestionJobRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create_job(
        self,
        *,
        ticker: str,
        company_id: UUID | None = None,
        status: str = "queued",
        filing_types: list[str] | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        documents_fetched: int = 0,
        documents_parsed: int = 0,
        chunks_indexed: int = 0,
        metrics_stored: int = 0,
        errors: list[dict[str, Any]] | None = None,
        started_at: datetime | None = None,
        completed_at: datetime | None = None,
    ) -> IngestionJob:
        job = IngestionJob(
            ticker=ticker.upper(),
            company_id=company_id,
            status=status,
            filing_types=filing_types or [],
            start_date=start_date,
            end_date=end_date,
            documents_fetched=documents_fetched,
            documents_parsed=documents_parsed,
            chunks_indexed=chunks_indexed,
            metrics_stored=metrics_stored,
            errors=errors or [],
            started_at=started_at,
            completed_at=completed_at,
        )
        self.session.add(job)
        self.session.flush()
        return job


class TraceRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create_trace(
        self,
        *,
        trace_type: str,
        chat_session_id: UUID | None = None,
        input: dict[str, Any] | None = None,
        filters: dict[str, Any] | None = None,
        candidates: list[dict[str, Any]] | None = None,
        keyword_candidates: list[dict[str, Any]] | None = None,
        vector_candidates: list[dict[str, Any]] | None = None,
        reranked_candidates: list[dict[str, Any]] | None = None,
        final_evidence: list[dict[str, Any]] | None = None,
        model_calls: list[dict[str, Any]] | None = None,
        output: dict[str, Any] | None = None,
        citation_validation: dict[str, Any] | None = None,
        metrics: dict[str, Any] | None = None,
        errors: list[dict[str, Any]] | None = None,
    ) -> RetrievalTrace:
        trace = RetrievalTrace(
            trace_type=trace_type,
            chat_session_id=chat_session_id,
            input=input or {},
            filters=filters or {},
            candidates=candidates or [],
            keyword_candidates=keyword_candidates or [],
            vector_candidates=vector_candidates or [],
            reranked_candidates=reranked_candidates or [],
            final_evidence=final_evidence or [],
            model_calls=model_calls or [],
            output=output,
            citation_validation=citation_validation or {},
            metrics=metrics or {},
            errors=errors or [],
        )
        self.session.add(trace)
        self.session.flush()
        return trace

    def get_trace(self, trace_id: UUID) -> RetrievalTrace | None:
        return self.session.get(RetrievalTrace, trace_id)
