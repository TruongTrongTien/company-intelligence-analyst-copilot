from app.rag.citations import validate_citations
from app.rag.evidence import EvidenceChunk


def test_validate_citations_accepts_known_ids() -> None:
    evidence = [
        EvidenceChunk(
            citation_id="C1",
            chunk_id="chunk-1",
            ticker="NVDA",
            company_name="NVIDIA Corporation",
            filing_type="10-K",
            filing_date="2025-02-26",
            section="Risk Factors",
            source_url="https://www.sec.gov/fixture",
            text="Supply constraints may affect product availability.",
        )
    ]

    result = validate_citations(["C1"], evidence)

    assert result.valid is True
    assert result.invalid_ids == []


def test_validate_citations_rejects_unknown_ids() -> None:
    evidence = []

    result = validate_citations(["C9"], evidence)

    assert result.valid is False
    assert result.invalid_ids == ["C9"]
