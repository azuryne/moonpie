"""
Graph state definition 
Defines the shape of data that flows through every node 
and get persisted by PostgresSaver at each checkpoint
"""

from typing import Annotated, Literal

from langchain_core.messages import AnyMessage
from langgraph.graph import add_messages
from typing_extensions import TypedDict


class RetrievedChunk(TypedDict):
    """One chunk pulled from pgvector"""
    chunk_id: int
    content: str
    title: str
    source_id: str
    topic: str
    page_number: int | None
    similarity: float 

Route = Literal["physics", "websearch", "answer", "finish"]

class State(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    summary: str
    retrieved_chunks: list[RetrievedChunk]
    web_results: list[dict]
    next_agent: str
    agent_hops: int      # loop guard (prevent infinite looping)