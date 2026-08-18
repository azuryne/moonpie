"""
Vector search over the chunks table using pgvector cosine similarity. 

Embeds the query with BGE-M3, finds the nearest chunks by cosine distance,
optionally filters by topic, joins to documents for citable metadata

"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import settings
from app.rag.embeddings import embed_texts_sequential
from app.rag.models import Chunk, Document

_engine = create_async_engine(
    settings.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://"),
    echo=False
)
_Session = async_sessionmaker(_engine, class_=AsyncSession, expire_on_commit=False)

async def search_chunks(
        query: str, 
        top_k: int | None = None, 
        topic: str | None = None, 
        similarity_threshold: float | None = None, 
) -> list[dict]:
    """
    Finds the chunks most similar to query. 

    Returns dicts with chunk-texts + document metadata + similarity score, 
    ordered most-similar first.
    """
    top_k = top_k or settings.TOP_K
    similarity_threshold = (
        similarity_threshold
        if similarity_threshold is not None
        else settings.SIMILARITY_THRESHOLD
    )

    # embed the query with the same model used at ingest time
    query_vector = embed_texts_sequential([query])[0]

    async with _Session() as session: 
        # cosine distance: 0 (identical) .. 2 (opposite). similarity = 1 - distance
        distance = Chunk.embedding.cosine_distance(query_vector).label("distance")
        stmt = (
            select(
                Chunk.id, 
                Chunk.content, 
                Chunk.page_number, 
                Chunk.topic, 
                Document.title, 
                Document.source_id,
                distance,
            )
            .join(Document, Chunk.document_id == Document.id)
            .order_by(distance)
            .limit(top_k)
        )
        if topic:
            stmt = stmt.where(Chunk.topic == topic)

        rows = (await session.execute(stmt)).all()

    results: list[dict] = []
    for row in rows: 
        similarity = 1.0 - float(row.distance)
        if similarity < similarity_threshold:
            continue
        results.append({
            "chunk_id": row.id, 
            "content": row.content, 
            "title": row.title, 
            "source_id": row.source_id,
            "topic": row.topic, 
            "page_number": row.page_number, 
            "similarity": round(similarity, 3),
        })
    return results