"""
Ingest pipeline orchestrator. 

Runs the full chain in one process. 

    Drive pull -> Parse -> Chunking -> Embedding -> Insert to Pgvector

Metadata comes from sources.yaml (keyed-in by drive_file_id). If a PDF has no
entry there, minimal metadata is derived from its filename so ingest still
works. Dedup via the ingested_files table: unchanged files are skipped. 

Usage: 
    uv run python -m ingest.run_ingest
    uv run python -m ingest.run_ingest --mode sequential 
    uv run python -m ingest.run_ingest --reset  # wipe table first
"""

from __future__ import annotations
import argparse
import asyncio
import re
import time
from pathlib import Path

import yaml
from sqlalchemy import delete, select, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import settings
from app.rag.embeddings import embed_texts
from app.rag.models import Chunk as ChunkRow
from app.rag.models import Document, IngestedFiles
from ingest.chunker import chunk_pages
from ingest.drive_source import DriveFile, fetch_all_pdfs
from ingest.parsers import extract_pages

SOURCES_YAML = Path(__file__).parent / "sources.yaml"

# =============================
#           METADATA
# =============================

def load_sources_metadata() -> dict[str, dict]: 
    """Load sources.yaml into a dict keyed by drive_file_id"""
    if not SOURCES_YAML.exists():
        return {}
    with open(SOURCES_YAML, encoding="utf-8") as f:
        data = yaml.safe_load(f) or []
        print("check data", data)
    return {entry["drive_file_id"]: entry for entry in data if "drive_file_id" in entry}

def derive_metadata(drive_file: DriveFile, catalog: dict[str, dict]) -> dict:
    """Get metadata for a file. Prefer sources.yaml; fallback to filename"""
    if drive_file.file_id in catalog:
        entry = catalog[drive_file.file_id]
        return {
            "source_id": entry.get("source_id") or _source_id_from_name(drive_file.name),
            "title": entry.get("title") or drive_file.name,
            "authors": entry.get("authors"),
            "year": entry.get("year"),
            "topic": entry.get("topic", "unknown"),
            "subtopic": entry.get("subtopic"),
            "source_type": entry.get("source_type", "arxiv"),
            "url": entry.get("url"),
        }
    # Fallback: derive from filename "1110.2569 - Title here.pdf"
    return {
        "source_id": _source_id_from_name(drive_file.name),
        "title": _title_from_name(drive_file.name),
        "authors": None,
        "year": None,
        "topic": "unknown",
        "subtopic": None,
        "source_type": "arxiv",
        "url": None,
    }


def _source_id_from_name(name: str) -> str: 
    """Pull the arXiv ID from a filename like '1100.2569 - Title.pdf'"""
    m = re.match(r"(\d{4}\.\d{4,5})", name)
    return m.group(1) if m else name.replace(".pdf", "")

def _title_from_name(name:str) -> str:
    """Everything after 'ID - ' in the filename. minus .pdf"""
    stripped = name.replace(".pdf", "")
    if " - " in stripped:
        return stripped.split(" - ", 1)[1]
    return stripped

# ============================================
#               DB HELPERS
# ============================================

def make_engine():
    """SQLAlchemy async needs the asyncpg driver in the URL"""
    url = settings.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")
    return create_async_engine(url, echo=False)

async def already_ingested(session: AsyncSession, file_id: str, file_hash: str) -> bool: 
    """True is exact has is already ingested"""
    row = await session.get(IngestedFiles, file_id)
    return row is not None and row.file_hash == file_hash

async def reset_tables(session: AsyncSession) -> None:
    """Wipe all ingest data. Used for --reset and benchmark reruns"""
    await session.execute(text(
        "TRUNCATE chunks, documents, ingested_files RESTART IDENTITY CASCADE"
    ))
    await session.commit()
    print(f"[reset] cleared chunks, documents and ingested files")

# ============================================
#           PER-DOCUMENT INGEST
# ============================================

async def ingest_one(
        session: AsyncSession, 
        drive_file: DriveFile, 
        catalog: dict[str, dict], 
        mode: str,
) -> int: 
    """
    Process one PDF end to end and insert its chunks
    Return chunk count per pdf
    """
    meta = derive_metadata(drive_file, catalog)
    print("Check metadata")

    # If the file_id was ingested before, but the content changed, remove the 
    # old document (cascade drop its chunks) then, re-insert fresh

    existing = await session.get(IngestedFiles, drive_file.file_id)
    if existing and existing.document_id:
        await session.execute(
            delete(Document).where(Document.id == existing.document_id)
        )

    # 1. Parse 
    pages = extract_pages(drive_file.content)
    if not pages: 
        print(f"    [skip] no extractable text in {drive_file.name}")
        return 0 

    # 2. Chunk 
    chunks = chunk_pages(pages)
    if not chunks:
        print(f"    [skip] no chunks produced for {drive_file.name}")
        return 0 

    # 3. Embed
    contents = [c.content for c in chunks]
    vectors = embed_texts(contents, mode=mode)

    # 4. Insert document row 
    doc = Document(
        source_id=meta["source_id"], 
        title=meta["title"],
        authors=meta["authors"],
        year=meta["year"], 
        topic=meta["topic"],
        subtopic=meta["subtopic"], 
        source_type=meta["source_type"],
        url=meta["url"],
        drive_file_id=drive_file.file_id,
    )
    session.add(doc)
    await session.flush()

    # 5. Insert chunk rows (denormalized metadata for fast filtered search)
    for chunk, vector in zip(chunks, vectors):
        session.add(ChunkRow(
            document_id=doc.id,
            chunk_index=chunk.chunk_index,
            content=chunk.content,
            embedding=vector,
            topic=meta["topic"],
            subtopic=meta["subtopic"],
            source_type=meta["source_type"],
            token_count=None,
            page_number=chunk.page_number,
        ))

    # 6. Record dedup marker (upsert-ish: delete old, add new)
    await session.execute(
        delete(IngestedFiles).where(IngestedFiles.drive_file_id == drive_file.file_id)
    )
    session.add(IngestedFiles(
        drive_file_id=drive_file.file_id,
        file_hash=drive_file.file_hash,
        document_id=doc.id,
    ))

    await session.commit()
    return len(chunks)

# =============================================
#               Main
# =============================================

async def run(mode: str, reset: bool) -> None:
    engine = make_engine()
    Session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    catalog = load_sources_metadata()
    print(f"[ingest] loaded {len(catalog)} entries from sources.yaml")

    pdfs = fetch_all_pdfs()

    started = time.perf_counter()
    total_chunks = 0 
    processed = 0 
    skipped = 0 

    async with Session() as session:
        if reset: 
            await reset_tables(session)

        for pdf in pdfs: 
            if not reset and await already_ingested(session, pdf.file_id, pdf.file_hash):
                print(f"[skip] already ingested: {pdf.name}")
                skipped += 1
                continue

            print(f"[ingest] {pdf.name}")
            n = await ingest_one(session, pdf, catalog, mode)
            total_chunks += n
            processed += 1
            print(f"  -> inserted {n} chunks")

    await engine.dispose()

    elapsed = time.perf_counter() - started
    print()
    print("=" * 50)
    print(f"mode:            {mode}")
    print(f"documents:       {processed} processed, {skipped} skipped")
    print(f"chunks inserted: {total_chunks}")
    print(f"time:            {elapsed:.1f}s")
    if total_chunks:
        print(f"throughput:      {total_chunks / elapsed:.1f} chunks/sec")

def main() -> None:
    parser = argparse.ArgumentParser(description="Moonpie ingest pipeline")
    parser.add_argument(
        "--mode",
        default="sequential",
        choices=["sequential", "multiprocessing", "gpu"],
        help="embedding strategy",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="wipe chunks/documents/ingested_files before ingesting",
    )
    args = parser.parse_args()
    asyncio.run(run(mode=args.mode, reset=args.reset))


if __name__ == "__main__":
    main()