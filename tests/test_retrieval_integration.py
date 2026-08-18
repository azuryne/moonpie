"""
Integration Test: Real vector seach against the real pgvector database

Requires postgres running with ingested data. Marked 'integration' so it
doesn't run in the fast unit suite
"""

import pytest

from app.rag import vector_store
from app.rag.vector_store import search_chunks


@pytest.fixture(autouse=True)
async def reset_engine():
    """Dispose the module-level engine after each test so connections
    don't leak across event loops."""
    yield
    await vector_store._engine.dispose()

@pytest.mark.integration 
@pytest.mark.asyncio
async def test_search_returns_relevant_chunks():
    """A physics query should retrieve topically relevant chunks"""
    results = await search_chunks("String theory extra dimensions", top_k=5)
    assert len(results) > 0, "expected some chunks for a corpus topic"

    first = results[0]
    assert "content" in first
    assert "source_id" in first
    assert "similarity" in first

    # Results are orderd most-similar-first (descending)
    similarities = [r["similarity"] for r in results]
    assert similarities == sorted(similarities, reverse=True), \
        "results should be ordered by similarity, highest first"

    # The top result should be reasonably relevant and not random match 
    assert first["similarity"] > 0.3, "top should be clear the relevance bar"

@pytest.mark.integration 
@pytest.mark.asyncio
async def test_search_respects_top_k():
    """top_k should cap the number of results"""
    results = await search_chunks("quantum mechanics", top_k=3)
    assert len(results) <= 3, "should return at most top_k results"