from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path


@dataclass(frozen=True)
class FixtureFiling:
    ticker: str
    company_name: str
    cik: str
    accession_number: str
    form_type: str
    filing_date: date
    source_url: str
    title: str
    path: Path


NVDA_FIXTURE = FixtureFiling(
    ticker="NVDA",
    company_name="NVIDIA Corporation",
    cik="0001045810",
    accession_number="0001045810-25-000023",
    form_type="10-K",
    filing_date=date(2025, 2, 26),
    source_url="https://www.sec.gov/Archives/edgar/data/1045810/fixture-nvda-2025-10k.htm",
    title="NVIDIA 2025 10-K",
    path=Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "nvda_10k_excerpt.txt",
)
