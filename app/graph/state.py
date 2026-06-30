"""
Graph state definition 

Defines the shape of data that flows through every node and get persisted by PostgresSaver at each checkpoint
"""

from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import add_messages
from langchain_core.messages import AnyMessage 

class State(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    summary: str