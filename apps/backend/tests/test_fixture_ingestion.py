from app.ingestion.service import IngestionService
from app.db.models import Company, Document, DocumentChunk


def test_fixture_ingestion_creates_company_document_and_chunks(session) -> None:
    service = IngestionService(session)

    job = service.ingest_fixture_company(
        ticker="NVDA",
        filing_types=["10-K"],
        start_date="2025-01-01",
        end_date="2026-06-16",
    )

    assert job.status == "succeeded"
    assert job.documents_fetched == 1
    assert job.documents_parsed == 1
    assert job.chunks_indexed == 3
    assert job.metrics_stored == 0
    assert job.errors == []


def test_fixture_ingestion_rejects_unsupported_ticker_with_validation_job(session) -> None:
    service = IngestionService(session)

    job = service.ingest_fixture_company(
        ticker="MSFT",
        filing_types=["10-K"],
        start_date="2025-01-01",
        end_date="2026-06-16",
    )

    assert job.ticker == "MSFT"
    assert job.status == "validation_error"
    assert job.company_id is None
    assert job.documents_fetched == 0
    assert job.chunks_indexed == 0
    assert job.errors == [
        {
            "code": "unsupported_ticker",
            "message": "Only the NVDA fixture is available in this vertical slice.",
        }
    ]


def test_fixture_ingestion_rejects_filters_that_exclude_fixture(session) -> None:
    service = IngestionService(session)

    job = service.ingest_fixture_company(
        ticker="NVDA",
        filing_types=["10-Q"],
        start_date="2025-03-01",
        end_date="2026-06-16",
    )

    assert job.status == "validation_error"
    assert job.company_id is None
    assert job.documents_fetched == 0
    assert job.chunks_indexed == 0
    assert session.query(Company).count() == 0
    assert session.query(Document).count() == 0
    assert session.query(DocumentChunk).count() == 0


def test_fixture_ingestion_marks_chunks_pending_embedding(session) -> None:
    service = IngestionService(session)

    service.ingest_fixture_company(
        ticker="NVDA",
        filing_types=["10-K"],
        start_date="2025-01-01",
        end_date="2026-06-16",
    )

    chunks = session.query(DocumentChunk).order_by(DocumentChunk.chunk_index).all()
    assert [chunk.embedding_status for chunk in chunks] == [
        "pending",
        "pending",
        "pending",
    ]
