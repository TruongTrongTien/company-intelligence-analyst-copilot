from datetime import date, datetime
from uuid import UUID, uuid4

import pytest
from sqlalchemy.exc import IntegrityError

from app.db.models import ChatMessage, ChatSession, Citation, IngestionJob
from app.db.repositories import (
    ChunkRepository,
    CompanyRepository,
    DocumentRepository,
    IngestionJobRepository,
    TraceRepository,
)
from app.db.session import create_db_engine


def test_company_repository_upserts_by_ticker(session) -> None:
    repo = CompanyRepository(session)
    first = repo.upsert_company(
        ticker="NVDA", name="NVIDIA Corporation", cik="0001045810"
    )
    second = repo.upsert_company(
        ticker="nvda", name="NVIDIA Corporation", cik="0001045810"
    )
    assert first.id == second.id
    assert second.ticker == "NVDA"


def test_document_and_chunk_repositories_store_citation_metadata(session) -> None:
    company = CompanyRepository(session).upsert_company(
        ticker="NVDA", name="NVIDIA Corporation", cik="0001045810"
    )
    document = DocumentRepository(session).upsert_document(
        company_id=company.id,
        accession_number="0001045810-25-000023",
        form_type="10-K",
        filing_date=date(2025, 2, 26),
        source_url="https://www.sec.gov/Archives/edgar/data/1045810/fixture-nvda-2025-10k.htm",
        title="NVIDIA 2025 10-K",
        text_hash="fixture-hash",
        parse_status="succeeded",
    )
    chunk = ChunkRepository(session).replace_chunks(
        document_id=document.id,
        company_id=company.id,
        chunks=[
            {
                "chunk_index": 0,
                "section": "Risk Factors",
                "text": "We depend on third parties for manufacturing.",
                "token_count": 8,
                "source_url": document.source_url,
            }
        ],
    )[0]
    chat_session = ChatSession(title="Risk review")
    session.add(chat_session)
    session.flush()
    message = ChatMessage(
        session_id=chat_session.id,
        role="assistant",
        content="NVIDIA describes supply-chain risks.",
        answer_type="grounded_answer",
        selected_tickers=["NVDA"],
        citation_payload=[],
    )
    session.add(message)
    session.flush()
    citation = Citation(
        citation_label="C1",
        chat_message_id=message.id,
        report_id=None,
        chunk_id=chunk.id,
        document_id=document.id,
        ticker=company.ticker,
        filing_type=document.form_type,
        filing_date=document.filing_date,
        section=chunk.section,
        source_url=chunk.source_url,
        excerpt=chunk.text,
        display_order=1,
    )
    session.add(citation)
    session.flush()

    assert chunk.section == "Risk Factors"
    assert chunk.source_url == document.source_url
    assert citation.citation_label == "C1"
    assert citation.excerpt == "We depend on third parties for manufacturing."
    assert citation.display_order == 1


def test_chunk_replacement_preserves_citation_display_metadata(session) -> None:
    company = CompanyRepository(session).upsert_company(
        ticker="NVDA", name="NVIDIA Corporation", cik="0001045810"
    )
    document = DocumentRepository(session).upsert_document(
        company_id=company.id,
        accession_number="0001045810-25-000023",
        form_type="10-K",
        filing_date=date(2025, 2, 26),
        source_url="https://www.sec.gov/Archives/edgar/data/1045810/fixture-nvda-2025-10k.htm",
        title="NVIDIA 2025 10-K",
        text_hash="fixture-hash",
        parse_status="succeeded",
    )
    chunk = ChunkRepository(session).replace_chunks(
        document_id=document.id,
        company_id=company.id,
        chunks=[
            {
                "chunk_index": 0,
                "section": "Risk Factors",
                "text": "Original citation text.",
                "token_count": 3,
                "source_url": document.source_url,
            }
        ],
    )[0]
    citation = Citation(
        citation_label="C1",
        report_id=uuid4(),
        chunk_id=chunk.id,
        document_id=document.id,
        ticker=company.ticker,
        filing_type=document.form_type,
        filing_date=document.filing_date,
        section=chunk.section,
        source_url=chunk.source_url,
        excerpt=chunk.text,
        display_order=1,
    )
    session.add(citation)
    session.flush()

    ChunkRepository(session).replace_chunks(
        document_id=document.id,
        company_id=company.id,
        chunks=[
            {
                "chunk_index": 0,
                "section": "Risk Factors",
                "text": "Replacement text.",
                "token_count": 2,
                "source_url": document.source_url,
            }
        ],
    )
    session.refresh(citation)

    assert citation.chunk_id is None
    assert citation.excerpt == "Original citation text."


def test_json_payloads_track_in_place_mutations(session) -> None:
    job = IngestionJobRepository(session).create_job(
        ticker="NVDA",
        filing_types=["10-K"],
        errors=[],
    )
    trace = TraceRepository(session).create_trace(
        trace_type="chat",
        input={"question": "What are the risks?"},
        metrics={},
    )

    job.errors.append({"stage": "parse", "message": "warning"})
    trace.metrics["latency_ms"] = 12
    session.commit()
    session.expire_all()

    stored_job = session.get(type(job), job.id)
    stored_trace = session.get(type(trace), trace.id)
    assert stored_job is not None
    assert stored_trace is not None
    assert stored_job.errors == [{"stage": "parse", "message": "warning"}]
    assert stored_trace.metrics == {"latency_ms": 12}


def test_company_coverage_uses_one_latest_job_when_timestamps_tie(session) -> None:
    company = CompanyRepository(session).upsert_company(
        ticker="NVDA", name="NVIDIA Corporation", cik="0001045810"
    )
    document = DocumentRepository(session).upsert_document(
        company_id=company.id,
        accession_number="0001045810-25-000023",
        form_type="10-K",
        filing_date=date(2025, 2, 26),
        source_url="https://www.sec.gov/Archives/edgar/data/1045810/fixture-nvda-2025-10k.htm",
        title="NVIDIA 2025 10-K",
        text_hash="fixture-hash",
        parse_status="succeeded",
    )
    ChunkRepository(session).replace_chunks(
        document_id=document.id,
        company_id=company.id,
        chunks=[
            {
                "chunk_index": 0,
                "section": "Risk Factors",
                "text": "Supply chain concentration risk.",
                "token_count": 4,
                "source_url": document.source_url,
            }
        ],
    )
    timestamp = datetime(2026, 6, 16, 12, 0, 0)
    completed_at = datetime(2026, 6, 16, 12, 5, 0)
    session.add_all(
        [
            IngestionJob(
                id=UUID(int=1),
                ticker="NVDA",
                company_id=company.id,
                status="running",
                filing_types=["10-K"],
                created_at=timestamp,
                updated_at=timestamp,
            ),
            IngestionJob(
                id=UUID(int=2),
                ticker="NVDA",
                company_id=company.id,
                status="succeeded",
                filing_types=["10-K"],
                created_at=timestamp,
                updated_at=timestamp,
                completed_at=completed_at,
            ),
        ]
    )
    session.flush()

    coverage = CompanyRepository(session).list_company_coverage()

    assert len(coverage) == 1
    [row] = coverage
    assert row["ticker"] == "NVDA"
    assert row["document_count"] == 1
    assert row["chunk_count"] == 1
    assert row["last_successful_ingestion_at"] == completed_at
    assert row["ingestion_status"] == "succeeded"


def test_citation_requires_exactly_one_owner(session) -> None:
    invalid = Citation(
        citation_label="C1",
        chat_message_id=None,
        report_id=None,
        ticker="NVDA",
        filing_type="10-K",
        filing_date=date(2025, 2, 26),
        section="Risk Factors",
        source_url="https://www.sec.gov/fixture",
        excerpt="Evidence.",
        display_order=1,
    )
    session.add(invalid)

    with pytest.raises(IntegrityError):
        session.flush()


def test_runtime_engine_does_not_apply_sqlite_test_hooks() -> None:
    engine = create_db_engine("sqlite+pysqlite:///:memory:")

    with engine.connect() as connection:
        enabled = connection.exec_driver_sql("PRAGMA foreign_keys").scalar_one()

    assert enabled == 0
