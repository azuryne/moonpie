"""
Integration test for graph.

Verify the real graph wires together and runs end-to-end agains the 
Groq + pgvector. 

Deliberately do not assert which route the LLM picks or how many 
chunks come back - this is non-deterministic LLM behavior, 
covered by the deterministic unit tests instead.

This script only prove the machine runs
"""

import pytest
from langchain_core.messages import AIMessage, HumanMessage

from app.database import close_db, init_db
from app.graph.builder import build_graph


@pytest.fixture
async def graph():
    await init_db()
    g = build_graph()
    yield g
    await close_db()

def _initial_state(question: str) -> dict:
    return { 
        "messages": [HumanMessage(content="question")],
        "agent_hops": 0, 
        "retrieved_chunks": [],
        "web_results": [],
    }

@pytest.mark.flaky(reruns=2, reruns_delay=2)
@pytest.mark.integration
@pytest.mark.asyncio
async def test_graph_completes_and_answers(graph):
    """The graph runs end to end and produces an answer message.
    
    This proves the real wiring works: supervisor -> agent -> back at sv -> finish
    -> summarize check -> end, with real Groq + pgvector connected
    """

    config = {"configurable": {"thread_id": "test-complete"}}
    result = await graph.ainvoke(_initial_state("explain string theory?"), config=config)

    # Pipeline produces a final AI message with content
    last = result["messages"][-1]
    assert isinstance(last, AIMessage), "last message should be AI answer"
    assert last.content, "expected a non-empty answer"

@pytest.mark.flaky(reruns=2, reruns_delay=2)
@pytest.mark.integration
@pytest.mark.asyncio
async def test_graph_terminates_with_hop_limit(graph):
    """
    The graph always terminates - never exceeds the hop guard. 

    Safety property of the wiring
    """
    config = {"configurable": {"thread_id": "test-hops"}}
    result = await graph.ainvoke(_initial_state("explain quantum entanglement"), config=config)

    assert result.get("agent_hops", 0) <= 4, "hop guard must cap routing"

@pytest.mark.flaky(reruns=2, reruns_delay=2)
@pytest.mark.integration
@pytest.mark.asyncio
async def test_graph_persists_state(graph):
    """
    The checkpointer persists conversation state across invocations. 

    Proves the real Postgres checkpointer is wired correctly - a second
    turn on the same thread sees the first turn's message
    """
    config = {"configurable": {"thread_id": "test-persists"}}
    await graph.ainvoke(_initial_state("hai"), config=config)

    # One second turn, same thread should carry same history over
    result = await graph.ainvoke(
        {
         "messages": [HumanMessage(content="thanks")],
         "agent_hops": 0, 
         "retrieved_chunks": [],
         "web_results": []
        },
        config=config
    )

    assert len(result["messages"]) >= 3, "checkpointer should persists prior turns"