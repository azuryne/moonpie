"""
Extract text from PDF bytes

Takes the raw bytes from a DriveFile and pulls out the text, page by page.
Keeps page number so chunks can later be tracked back to a location. 
"""

from __future__ import annotations

import io
from dataclasses import dataclass

from pypdf import PdfReader


@dataclass
class Page: 
    """One Page of extracted text"""
    page_number: int 
    text: str

def _clean_text(text: str) -> str:
    """Remove null bytes and other control chars Postgres won't store.

    PDFs sometimes yield stray 0x00 (null) bytes and other control
    characters during text extraction. Postgres rejects null bytes in
    text columns, so we strip them before they reach the database.
    """
    # Remove null bytes explicitly
    text = text.replace("\x00", "")
    # Remove other C0 control chars except tab (\t), newline (\n), carriage return (\r)
    text = "".join(
        ch for ch in text
        if ch in "\t\n\r" or ord(ch) >= 32
    )
    return text

def extract_pages(pdf_bytes: bytes) -> list[Page]:
    """
    Extract text from each page of a PDF. 

    Returns a list of Page objects. Pages that extract to empty/whitespace
    (e.g. scanned images with no text layer) are skipped
    """

    reader = PdfReader(io.BytesIO(pdf_bytes))
    pages: list[Page] = []
    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        text = _clean_text(text).strip()
        if text: # skip if images
            pages.append(Page(page_number=i, text=text))
    return pages

def extract_full_text(pdf_bytes: bytes) -> str: 
    """Convenience: all pages joined into one string"""
    pages = extract_pages(pdf_bytes)
    return "\n\n".join(p.text for p in pages)