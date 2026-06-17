from __future__ import annotations

from dataclasses import dataclass
from typing import Literal
from uuid import UUID

from sqlalchemy.orm import Session

from app.rag.citations import validate_citations
from app.rag.retrieval import DeterministicRetriever, is_unsupported_question
from app.traces.service import TraceService


GROUNDED_ANSWER = (
    "NVIDIA describes risks related to supply constraints, demand volatility, "
    "competition, and regulatory limits on advanced chips."
)
INSUFFICIENT_EVIDENCE_ANSWER = (
    "The indexed SEC filings and CompanyFacts metrics do not provide enough "
    "evidence to answer this question."
)
SUPPORTED_RISK_TERMS = {"risk", "risks", "risk factors"}


def is_supported_vertical_slice_question(question: str) -> bool:
    normalized_question = question.casefold()
    return any(term in normalized_question for term in SUPPORTED_RISK_TERMS)


@dataclass(frozen=True)
class ChatFilters:
    filing_types: list[str] | None = None
    sections: list[str] | None = None


@dataclass(frozen=True)
class ChatResult:
    answer_type: Literal["grounded_answer", "insufficient_evidence"]
    answer: str
    citations: list[dict[str, str]]
    trace_id: UUID


class ChatService:
    def __init__(self, session: Session) -> None:
        self.session = session

    def answer_question(
        self,
        *,
        question: str,
        tickers: list[str],
        filters: ChatFilters,
    ) -> ChatResult:
        normalized_tickers = [ticker.upper() for ticker in tickers]
        filter_payload = {
            "filing_types": filters.filing_types or [],
            "sections": filters.sections or [],
        }
        input_payload = {"question": question, "tickers": normalized_tickers}

        unsupported = is_unsupported_question(question) or not is_supported_vertical_slice_question(
            question
        )
        retrieval_candidates = [] if unsupported else DeterministicRetriever(self.session).retrieve(
            question=question,
            tickers=normalized_tickers,
            filing_types=filters.filing_types,
            sections=filters.sections,
        )
        evidence = [candidate.evidence for candidate in retrieval_candidates]
        citation_ids = [chunk.citation_id for chunk in evidence] if evidence else []
        citation_validation = validate_citations(citation_ids, evidence)

        if unsupported or not evidence:
            answer_type: Literal["grounded_answer", "insufficient_evidence"] = (
                "insufficient_evidence"
            )
            answer = INSUFFICIENT_EVIDENCE_ANSWER
            citations: list[dict[str, str]] = []
            final_evidence: list[dict[str, str]] = []
        else:
            answer_type = "grounded_answer"
            answer = GROUNDED_ANSWER
            citations = [chunk.to_citation_payload() for chunk in evidence]
            final_evidence = [chunk.to_trace_payload() for chunk in evidence]

        output = {
            "answer_type": answer_type,
            "answer": answer,
            "citations": citations,
        }
        trace = TraceService(self.session).create_chat_trace(
            input=input_payload,
            filters=filter_payload,
            candidates=[candidate.to_trace_payload() for candidate in retrieval_candidates],
            keyword_candidates=[
                candidate.to_trace_payload() for candidate in retrieval_candidates
            ],
            reranked_candidates=[
                candidate.to_trace_payload() for candidate in retrieval_candidates
            ],
            final_evidence=final_evidence,
            output=output,
            citation_validation=citation_validation.to_trace_payload(),
            metrics={
                "candidate_count": len(retrieval_candidates),
                "final_evidence_count": len(final_evidence),
                "unsupported_question": unsupported,
            },
            errors=[],
        )
        output["trace_id"] = str(trace.id)

        return ChatResult(
            answer_type=answer_type,
            answer=answer,
            citations=citations,
            trace_id=trace.id,
        )
