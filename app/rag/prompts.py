"""Assemble prompts from constants and retrieved data"""

from __future__ import annotations

from app.constant import MOONPIE_PERSONA
from app.graph.state import RetrievedChunk

def format_chunks_for_prompt(chunks: list[RetrievedChunk]) -> str: 
    if not chunks: 
        return "No relevant sources were found in the corpus"
    lines = ["Here are the relevant sources from the physics corpus:\n"]
    for i, chunk in enumerate(chunks, start=1):
        title = chunk.get("title", "Unknown source")
        source_id = chunk.get("source_id", "")
        content = chunk.get("content", "")
        lines.append(f"[{i}] {title} (arXiv {source_id}):\n{content}\n")
    return "\n".join(lines)

def build_physics_prompt(chunks: list[RetrievedChunk]) -> str:
    sources_block = format_chunks_for_prompt(chunks)
    return  f"{MOONPIE_PERSONA}\n\n{sources_block}"