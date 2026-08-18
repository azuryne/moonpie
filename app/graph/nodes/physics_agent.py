"""
Physics Agent - The RAG node

Takes the user's latest question, retrieves the relevant chunks from pgvector, 
injects them into the prompt, and generates a grounded answer in Moonpie's voice.
Writes both answer to message and the chunks used to (to state, for citation display later)
"""

from __future__ import annotations

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from app.graph.state import State
from app.llm import get_llm
from app.rag.prompts import build_physics_prompt
from app.rag.vector_store import search_chunks


async def physics_agent(state: State) -> dict: 
    # Find the user's question
    query = _latest_human_text(state["messages"])
    if not query:
        return {
            "messages": [AIMessage(content="I didn't catch a question dear."
                                   "What would you like to know?")],
            "retrieved_chunks": [],
        }

    # Search pgvector for relevant chunks
    chunks = await search_chunks(query)

    # Submit chunks into physics system prompt
    system_prompt = build_physics_prompt(chunks)

    # Ask the LLM, giving it to the system prompt + conversation 
    llm = get_llm(streaming=False)
    prompt_messages = [SystemMessage(content=system_prompt)] + state["messages"]
    print("TENGOK PROMPT MESSSAGE")


    # DEBUG — remove after
    print("system_prompt type:", type(system_prompt))
    for i, m in enumerate(prompt_messages):
        print(f"message {i} type:", type(m), "| repr:", repr(m)[:80])

    response = llm.invoke(prompt_messages)

    # Return the answer + the chunks used (chunks used for citations
    return { 
        "messages": [AIMessage(content=response.content)],
        "retrieved_chunks": chunks,
    }
    

def _latest_human_text(messages: list) -> str | None: 
    """Walk backwards through messages, return the latest human message"""
    for msg in reversed(messages):
        if isinstance(msg, HumanMessage):
            return msg.content
    return None