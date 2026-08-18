"""Unit test for Physics agent (LLM + search mocked)"""

from unittest.mock import AsyncMock, Mock, patch
import pytest
from langchain_core.messages import HumanMessage
from app.graph.nodes.physics_agent import physics_agent

MOCK_CHUNKS = [
    {
        "chunk_id": 1,
        "content": "String theory posits vibrating strings",
        "title": "String Theory Perspective", 
        "source_id": "1101.232",
        "page_number": 3,
        "similarity": 0.62,
    },
    {
        "chunk_id": 2,
        "content": "Extra dimensions are compactified", 
        "title": "Calabi-Yau Metrics", 
        "source_id": "3219.3112",
        "topic": "string_theory", 
        "page_number": 7, 
        "simialrity": 0.58,
    },
]

@pytest.mark.asyncio
@patch("app.graph.nodes.physics_agent.get_llm")
@patch("app.graph.nodes.physics_agent.search_chunks")
async def test_physics_agent_retrieves_and_answers(mock_search, mock_get_llm): 
    mock_search.return_value = MOCK_CHUNKS
    mock_response = Mock()
    mock_response.content = "Strings vibrate, [1]"
    mock_llm = Mock()
    mock_llm.invoke.return_value = mock_response
    mock_get_llm.return_value = mock_llm

    state = {
        "messages": [HumanMessage(content="what is string theory")],
        "retrieved_chunks": [],
    }

    result = await physics_agent(state)
    mock_search.assert_awaited_once_with("what is string theory")
    assert result["retrieved_chunks"] == MOCK_CHUNKS
    assert result["messages"][0].content == "Strings vibrate, [1]"

@pytest.mark.asyncio
@patch("app.graph.nodes.physics_agent.get_llm")
@patch("app.graph.nodes.physics_agent.search_chunks")
async def test_physics_agent_handles_no_chunks(mock_search, mock_get_llm):
    mock_search.return_value = []
    mock_response = Mock()
    mock_response.content = "I don't have sources on that dear"
    mock_llm = Mock()
    mock_llm.invoke.return_value = mock_response
    mock_get_llm.return_value = mock_llm

    state = { 
        "messages": [HumanMessage(content="What is quantum gravity?")],
        "retrieved_chunks": [],
    }
    result = await physics_agent(state)

    assert result["messages"][0].content
    assert result["retrieved_chunks"] == []
