from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.errors import ServiceError
from app.db.models import RetrievalTrace
from app.db.repositories import TraceRepository


class TraceService:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create_chat_trace(
        self,
        *,
        input: dict[str, Any],
        filters: dict[str, Any],
        candidates: list[dict[str, Any]],
        keyword_candidates: list[dict[str, Any]],
        reranked_candidates: list[dict[str, Any]],
        final_evidence: list[dict[str, Any]],
        output: dict[str, Any],
        citation_validation: dict[str, Any],
        metrics: dict[str, Any],
        errors: list[dict[str, Any]] | None = None,
    ) -> RetrievalTrace:
        return TraceRepository(self.session).create_trace(
            trace_type="chat",
            input=input,
            filters=filters,
            candidates=candidates,
            keyword_candidates=keyword_candidates,
            vector_candidates=[],
            reranked_candidates=reranked_candidates,
            final_evidence=final_evidence,
            model_calls=[],
            output=output,
            citation_validation=citation_validation,
            metrics=metrics,
            errors=errors or [],
        )

    def get_trace(self, trace_id: UUID) -> RetrievalTrace:
        trace = TraceRepository(self.session).get_trace(trace_id)
        if trace is None:
            raise ServiceError("not_found", "Trace was not found.", status_code=404)
        return trace
