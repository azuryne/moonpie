"""
Graphs test
Covers: summarization trigger, context trimming and state schema
"""

import pytest
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.messages.utils import (
    trim_messages,
    count_tokens_approximately,
)

from app.graph.nodes.summarize import should_summarize
from app.config import settings

def test_no_summarize_below_threshold():
    state = {"messages": [HumanMessage(content="hi")] * 5}
    assert should_summarize(state) == "__end__"

def test_summarize_above_threhsold():
    messages = [HumanMessage(content=f"msg {i}") for i in range (settings.SUMMARY_THRESHOLD + 1)]
    assert should_summarize({"messages": messages}) == "summarize"

def test_no_summarize_at_exact_threshold():
    messages = [HumanMessage(content=f"messages {i}") for i in range (settings.SUMMARY_THRESHOLD)]
    assert should_summarize({"messages": messages}) == "__end__"

def test_no_summarize_empty():
    assert should_summarize({"messages" : []}) == "__end__"

def test_trim_respects_token_budget():
    messages = []
    for i in range(50):
        messages.append(HumanMessage(content=f"Message number {i} " * 50))
        messages.append(AIMessage(content=f"Response {i} " * 50))

    trimmed = trim_messages(
        messages,
        strategy="last",
        max_tokens=settings.MAX_RECENT_TOKENS,
        token_counter=count_tokens_approximately,
        start_on="human"
    )

    assert len(trimmed) < len(messages)
    assert count_tokens_approximately(trimmed) < settings.MAX_RECENT_TOKENS

def test_state_supports_summary():
    from app.graph.state import State
    state: State = {"messages": [], "summary": "User asks about dinasour"}
    assert state["summary"] == "User asks about dinasour"