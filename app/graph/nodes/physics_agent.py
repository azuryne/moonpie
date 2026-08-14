"""
Physics Agent - The RAG node

Takes the user's latest question, retrieves the relevant chunks from pgvector, 
injects them into the prompt, and generates a grounded answer in Moonpie's voice.
Writes both answer to message and the chunks used to (to state, for citation display later)
"""

from __future__ import annotations

from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from app.graph.state import State
from app.llm import get_llm
from app.rag.prompts import build_physics_prompt
from app.rag.vector_store