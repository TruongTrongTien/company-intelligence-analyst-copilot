from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class EvidenceChunk:
    citation_id: str
    chunk_id: str
    ticker: str
    company_name: str
    filing_type: str
    filing_date: str
    section: str
    source_url: str
    text: str

    def to_trace_payload(self) -> dict[str, str]:
        return asdict(self)

    def to_citation_payload(self) -> dict[str, str]:
        payload = asdict(self)
        payload["excerpt"] = payload.pop("text")
        return payload
