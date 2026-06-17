from __future__ import annotations

from dataclasses import dataclass


SECTION_HEADINGS = {
    "Business",
    "Risk Factors",
    "Management Discussion and Analysis",
}


@dataclass(frozen=True)
class ParsedSection:
    section: str
    text: str


def parse_filing_sections(text: str) -> list[ParsedSection]:
    sections: list[ParsedSection] = []
    current_heading: str | None = None
    current_lines: list[str] = []

    def append_current() -> None:
        if current_heading is None:
            return
        section_text = " ".join(current_lines).strip()
        if section_text:
            sections.append(ParsedSection(section=current_heading, text=section_text))

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line in SECTION_HEADINGS:
            append_current()
            current_heading = line
            current_lines = []
            continue
        if current_heading is not None:
            current_lines.append(line)

    append_current()
    return sections
