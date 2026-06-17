from __future__ import annotations

from dataclasses import dataclass

from app.rag.evidence import EvidenceChunk


@dataclass(frozen=True)
class CitationValidationResult:
    valid: bool
    invalid_ids: list[str]

    def to_trace_payload(self) -> dict[str, object]:
        return {"valid": self.valid, "invalid_ids": self.invalid_ids}


def validate_citations(
    citation_ids: list[str],
    evidence: list[EvidenceChunk],
) -> CitationValidationResult:
    known_ids = {chunk.citation_id for chunk in evidence}
    invalid_ids = [citation_id for citation_id in citation_ids if citation_id not in known_ids]
    return CitationValidationResult(valid=not invalid_ids, invalid_ids=invalid_ids)
