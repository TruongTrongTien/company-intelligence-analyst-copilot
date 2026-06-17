from __future__ import annotations

import re
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Company, Document, DocumentChunk
from app.rag.evidence import EvidenceChunk


WORD_PATTERN = re.compile(r"[A-Za-z0-9]+")
UNSUPPORTED_PHRASES = ("private analyst report", "stock price", "last week")
UNSUPPORTED_WORDS = {"buy", "sell"}
STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "did",
    "from",
    "how",
    "in",
    "is",
    "k",
    "latest",
    "many",
    "of",
    "on",
    "the",
    "to",
    "what",
    "work",
}


@dataclass(frozen=True)
class RetrievalCandidate:
    evidence: EvidenceChunk
    score: int
    chunk_index: int

    def to_trace_payload(self) -> dict[str, object]:
        payload = self.evidence.to_trace_payload()
        payload["score"] = self.score
        payload["chunk_index"] = self.chunk_index
        return payload


def is_unsupported_question(question: str) -> bool:
    normalized_question = question.lower()
    if any(phrase in normalized_question for phrase in UNSUPPORTED_PHRASES):
        return True

    question_words = set(WORD_PATTERN.findall(normalized_question))
    return bool(question_words & UNSUPPORTED_WORDS)


def normalize_term(value: str) -> str:
    term = value.lower()
    if len(term) > 3 and term.endswith("s"):
        return term[:-1]
    return term


def text_terms(text: str) -> set[str]:
    return {
        normalized_term
        for word in WORD_PATTERN.findall(text)
        if (normalized_term := normalize_term(word)) not in STOPWORDS
    }


def normalize_label(value: str) -> str:
    return value.casefold()


class DeterministicRetriever:
    def __init__(self, session: Session) -> None:
        self.session = session

    def retrieve(
        self,
        *,
        question: str,
        tickers: list[str],
        filing_types: list[str] | None = None,
        sections: list[str] | None = None,
        limit: int = 3,
    ) -> list[RetrievalCandidate]:
        normalized_tickers = [ticker.upper() for ticker in tickers]
        normalized_filing_types = (
            [filing_type.upper() for filing_type in filing_types] if filing_types else None
        )
        normalized_sections = (
            {normalize_label(section) for section in sections} if sections else None
        )

        statement = (
            select(Company, Document, DocumentChunk)
            .join(Document, Document.company_id == Company.id)
            .join(DocumentChunk, DocumentChunk.document_id == Document.id)
            .where(Company.ticker.in_(normalized_tickers))
            .order_by(Document.filing_date.desc(), DocumentChunk.chunk_index.asc())
        )
        if normalized_filing_types:
            statement = statement.where(Document.form_type.in_(normalized_filing_types))

        terms = text_terms(question)
        candidates: list[RetrievalCandidate] = []
        for company, document, chunk in self.session.execute(statement):
            if normalized_sections and normalize_label(chunk.section) not in normalized_sections:
                continue
            candidate_terms = text_terms(f"{chunk.section} {chunk.text}")
            score = len(terms & candidate_terms)
            if score == 0:
                continue
            candidates.append(
                RetrievalCandidate(
                    evidence=EvidenceChunk(
                        citation_id="",
                        chunk_id=str(chunk.id),
                        ticker=company.ticker,
                        company_name=company.name,
                        filing_type=document.form_type,
                        filing_date=document.filing_date.isoformat(),
                        section=chunk.section,
                        source_url=chunk.source_url,
                        text=chunk.text,
                    ),
                    score=score,
                    chunk_index=chunk.chunk_index,
                )
            )

        ranked_candidates = sorted(
            candidates,
            key=lambda candidate: (-candidate.score, candidate.chunk_index),
        )[:limit]

        return [
            RetrievalCandidate(
                evidence=EvidenceChunk(
                    citation_id=f"C{index}",
                    chunk_id=candidate.evidence.chunk_id,
                    ticker=candidate.evidence.ticker,
                    company_name=candidate.evidence.company_name,
                    filing_type=candidate.evidence.filing_type,
                    filing_date=candidate.evidence.filing_date,
                    section=candidate.evidence.section,
                    source_url=candidate.evidence.source_url,
                    text=candidate.evidence.text,
                ),
                score=candidate.score,
                chunk_index=candidate.chunk_index,
            )
            for index, candidate in enumerate(ranked_candidates, start=1)
        ]
