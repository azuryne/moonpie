"""Unit tests for the supervisor's routing logic"""

from unittest.mock import Mock, patch

from langchain_core.messages import HumanMessage

from app.graph.nodes.supervisor import supervisor


def _mock_llm(response_text: str):
    """Build a mock LLM whose .invoke() return a message with given content"""
    mock_response = Mock()
    mock_response.content = response_text
    mock_llm = Mock()
    mock_llm.invoke.return_value = mock_response
    return mock_llm

@patch("app.graph.nodes.supervisor.get_llm")
def test_routes_physics(mock_get_llm):
    mock_get_llm.return_value = _mock_llm("physics")
    state = {"messages": [HumanMessage(content="what is string theory?")],
             "agent_hops": 0}
    result = supervisor(state)
    assert result["next_agent"] == "physics"
    assert result["agent_hops"] == 1


@patch("app.graph.nodes.supervisor.get_llm")
def test_routes_websearch(mock_get_llm):
    mock_get_llm.return_value = _mock_llm("websearch")
    state = {"messages": [HumanMessage(content="who plays Sheldon")],
             "agent_hops":0}
    result = supervisor(state)

    assert result["next_agent"] == "websearch"
    assert result["agent_hops"] == 1

@patch("app.graph.nodes.supervisor.get_llm")
def test_invalid_route_default_answer(mock_get_llm):
    mock_get_llm.return_value = _mock_llm("abc nonsene")
    state = {"messages": [HumanMessage(content="whaayt")],
             "agent_hops": 0}
    result = supervisor(state)

    assert result["next_agent"] == "answer"
    assert result["agent_hops"] == 1

def test_hop_limit_forces_finish():
    state = {"messages": [HumanMessage(content="how are u")],
             "agent_hops": 4}
    result = supervisor(state)
    assert result["next_agent"] == "finish"