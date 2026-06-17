from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.schemas import RetrievalTraceRead
from app.db.session import get_session
from app.traces.service import TraceService


router = APIRouter(tags=["traces"])


@router.get("/api/traces/{trace_id}", response_model=RetrievalTraceRead)
def get_trace(
    trace_id: UUID,
    session: Session = Depends(get_session),
) -> RetrievalTraceRead:
    return RetrievalTraceRead.model_validate(TraceService(session).get_trace(trace_id))
