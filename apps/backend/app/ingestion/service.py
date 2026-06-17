from __future__ import annotations

from datetime import date
from hashlib import sha256

from sqlalchemy.orm import Session

from app.db.models import IngestionJob, utc_now
from app.db.repositories import (
    ChunkRepository,
    CompanyRepository,
    DocumentRepository,
    IngestionJobRepository,
)
from app.ingestion.chunker import prepare_fixture_chunks
from app.ingestion.fixtures import NVDA_FIXTURE
from app.ingestion.parser import parse_filing_sections


def _coerce_date(value: date | str | None) -> date | None:
    if value is None or isinstance(value, date):
        return value
    return date.fromisoformat(value)


def _fixture_matches_request(
    *, filing_types: list[str], start_date: date | None, end_date: date | None
) -> bool:
    if NVDA_FIXTURE.form_type not in filing_types:
        return False
    if start_date is not None and NVDA_FIXTURE.filing_date < start_date:
        return False
    if end_date is not None and NVDA_FIXTURE.filing_date > end_date:
        return False
    return True


class IngestionService:
    def __init__(self, session: Session) -> None:
        self.session = session

    def ingest_fixture_company(
        self,
        *,
        ticker: str,
        filing_types: list[str],
        start_date: date | str | None = None,
        end_date: date | str | None = None,
    ) -> IngestionJob:
        normalized_ticker = ticker.upper()
        normalized_filing_types = [filing_type.upper() for filing_type in filing_types]
        parsed_start_date = _coerce_date(start_date)
        parsed_end_date = _coerce_date(end_date)

        if normalized_ticker != NVDA_FIXTURE.ticker:
            return IngestionJobRepository(self.session).create_job(
                ticker=normalized_ticker,
                status="validation_error",
                filing_types=normalized_filing_types,
                start_date=parsed_start_date,
                end_date=parsed_end_date,
                errors=[
                    {
                        "code": "unsupported_ticker",
                        "message": "Only the NVDA fixture is available in this vertical slice.",
                    }
                ],
                completed_at=utc_now(),
            )
        if not _fixture_matches_request(
            filing_types=normalized_filing_types,
            start_date=parsed_start_date,
            end_date=parsed_end_date,
        ):
            return IngestionJobRepository(self.session).create_job(
                ticker=normalized_ticker,
                status="validation_error",
                filing_types=normalized_filing_types,
                start_date=parsed_start_date,
                end_date=parsed_end_date,
                errors=[
                    {
                        "code": "fixture_excluded_by_filters",
                        "message": "The NVDA 10-K fixture is outside the requested filters.",
                    }
                ],
                completed_at=utc_now(),
            )

        job = IngestionJobRepository(self.session).create_job(
            ticker=normalized_ticker,
            status="running",
            filing_types=normalized_filing_types,
            start_date=parsed_start_date,
            end_date=parsed_end_date,
            started_at=utc_now(),
        )
        company = CompanyRepository(self.session).upsert_company(
            ticker=NVDA_FIXTURE.ticker,
            name=NVDA_FIXTURE.company_name,
            cik=NVDA_FIXTURE.cik,
        )
        job.company_id = company.id

        fixture_text = NVDA_FIXTURE.path.read_text(encoding="utf-8")
        document = DocumentRepository(self.session).upsert_document(
            company_id=company.id,
            accession_number=NVDA_FIXTURE.accession_number,
            form_type=NVDA_FIXTURE.form_type,
            filing_date=NVDA_FIXTURE.filing_date,
            source_url=NVDA_FIXTURE.source_url,
            title=NVDA_FIXTURE.title,
            text_hash=sha256(fixture_text.encode("utf-8")).hexdigest(),
            parse_status="succeeded",
        )
        sections = parse_filing_sections(fixture_text)
        chunks = prepare_fixture_chunks(sections, source_url=NVDA_FIXTURE.source_url)
        indexed_chunks = ChunkRepository(self.session).replace_chunks(
            document_id=document.id,
            company_id=company.id,
            chunks=[
                {**chunk.__dict__, "embedding_status": "pending"}
                for chunk in chunks
            ],
        )

        job.status = "succeeded"
        job.documents_fetched = 1
        job.documents_parsed = 1
        job.chunks_indexed = len(indexed_chunks)
        job.metrics_stored = 0
        job.errors = []
        job.completed_at = utc_now()
        self.session.flush()
        return job
