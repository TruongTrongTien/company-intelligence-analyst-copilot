from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.schemas import ChatRequest, ChatResponse
from app.db.session import get_session
from app.rag.service import ChatFilters, ChatService


router = APIRouter(tags=["chat"])


@router.post("/api/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    session: Session = Depends(get_session),
) -> ChatResponse:
    result = ChatService(session).answer_question(
        question=request.question,
        tickers=request.tickers,
        filters=ChatFilters(
            filing_types=request.filters.filing_types,
            sections=request.filters.sections,
        ),
    )
    session.commit()
    return ChatResponse(
        answer_type=result.answer_type,
        answer=result.answer,
        citations=result.citations,
        trace_id=result.trace_id,
    )
