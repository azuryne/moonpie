"""Split extrcated texts into chunks for embedding

Strategy: split into ~chunk_size-character pieces, breaking at sentence
boundaries where possible so chunks don't cut mid-sentence. 
Keeps a small overlap between consecutive chunks so context isn't lost at boundaries. 
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from ingest.parsers import Page

_SENTENCE_MID = re.compile(r"(?<=[.!?])\s")

@dataclass
class Chunk:
    """A chunk of text ready to embed, with its source page"""
    chunk_index: int
    content: str
    page_number: int

def _split_sentences(text: str) -> list[str]:
    return [s.strip() for s in _SENTENCE_MID.split(text) if s.strip()]

def chunk_page(
        page: Page, 
        chunk_size: int = 800, 
        overlap: int = 150,
) -> list[str]: 
    """Split one page's text into ~chunk_size-char chunks at sentence
    boundaries, with `overlap` chars of the previous chunk carried into
    the next for context continuity."""

    sentences = _split_sentences(page.text)  # split page into list of sentences
    chunks: list[str] = []
    current = ""

    for sentence in sentences:
        if current and len(current) + len(sentence) + 1 > chunk_size:
            chunks.append(current.strip())
            # Start next chunk with an overlap tail of the previous one
            current = current[-overlap:] + " " + sentence
            print("Check current: ", current)
        else:
            current = (current + " " + sentence).strip() if current else sentence

    if current.strip():
        chunks.append(current.strip())

    return chunks

def chunk_pages(
        pages: list[Page],
        chunk_size: int = 800, 
        overlap: int = 150,
) -> list[Chunk]: 
    """
    Chunk every page, producing a flat list with running chunk_index
    and the source page_number attached to each chunk
    """
    result: list[Chunk] = []
    idx = 0
    for page in pages: 
        for content in chunk_page(page, chunk_size=chunk_size, overlap=overlap):
            result.append(
                Chunk(chunk_index=idx, content=content, page_number=page.page_number)
            )
            idx += 1
    return result
