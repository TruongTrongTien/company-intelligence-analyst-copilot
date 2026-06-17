from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.schemas import IngestCompanyRequest, IngestionJobResponse
from app.core.errors import ServiceError
from app.db.models import IngestionJob
from app.db.session import get_session
from app.ingestion.service import IngestionService


router = APIRouter(prefix="/api/ingest", tags=["ingestion"])


def _job_response(job: IngestionJob) -> IngestionJobResponse:
    return IngestionJobResponse(
        job_id=job.id,
        ticker=job.ticker,
        status=job.status,
        documents_fetched=job.documents_fetched,
        documents_parsed=job.documents_parsed,
        chunks_indexed=job.chunks_indexed,
        metrics_stored=job.metrics_stored,
        errors=job.errors,
    )


@router.post("/company", response_model=IngestionJobResponse)
def ingest_company(
    request: IngestCompanyRequest,
    session: Session = Depends(get_session),
) -> IngestionJobResponse:
    job = IngestionService(session).ingest_fixture_company(
        ticker=request.ticker,
        filing_types=request.filing_types,
        start_date=request.start_date,
        end_date=request.end_date,
    )
    session.commit()
    session.refresh(job)
    return _job_response(job)


@router.get("/jobs/{job_id}", response_model=IngestionJobResponse)
def get_ingestion_job(
    job_id: UUID,
    session: Session = Depends(get_session),
) -> IngestionJobResponse:
    job = session.get(IngestionJob, job_id)
    if job is None:
        raise ServiceError("not_found", "Ingestion job was not found.", status_code=404)
    return _job_response(job)
