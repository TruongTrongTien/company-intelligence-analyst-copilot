from __future__ import annotations

from dataclasses import dataclass

from app.ingestion.parser import ParsedSection


@dataclass(frozen=True)
class PreparedChunk:
    chunk_index: int
    section: str
    text: str
    token_count: int
    source_url: str


def prepare_fixture_chunks(
    sections: list[ParsedSection], *, source_url: str
) -> list[PreparedChunk]:
    if len(sections) <= 3:
        chunk_sections = [(section.section, section.text) for section in sections]
    else:
        first_chunks = [(section.section, section.text) for section in sections[:2]]
        remaining = sections[2:]
        combined_text = " ".join(section.text for section in remaining).strip()
        chunk_sections = [*first_chunks, (remaining[0].section, combined_text)]

    return [
        PreparedChunk(
            chunk_index=index,
            section=section,
            text=text,
            token_count=max(1, len(text.split())),
            source_url=source_url,
        )
        for index, (section, text) in enumerate(chunk_sections)
    ]
