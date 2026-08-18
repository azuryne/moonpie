"""
Websearch Agent: Handles questions about The Big Bang Theory show itself. 

Searches the web (characters, actors, trivia). Injects results
into the prompt, answer as MoonPie. 
"""

from __future__ import annotations

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from app.graph.state import State
from app.llm import get_llm
from app.rag.prompts import build_websearch_prompt
from app.rag.web_search import web_search


async def websearch_agent(state: State) -> dict:
    # Find the user's question 
    query = _latest_human_text(state["messages"])
    if not query: 
        return { 
            "messages": [AIMessage(content="What would you like to know, dear?")],
            "web_results": [],
        }

    # Search the web (this is sync)
    results = web_search(query)

    # Ask the LLM 
    llm = get_llm(streaming=False)
    system_prompt = build_websearch_prompt(results)

    prompt_messages = [SystemMessage(content=system_prompt)] + state["messages"]
    response = llm.invoke(prompt_messages)

    return { 
        "messages": [AIMessage(content=response.content)],
        "web_results": results,
    }



def _latest_human_text(messages: list) -> str | None:
    for msg in reversed(messages):
        if isinstance(msg, HumanMessage):
            return msg.content
    return None
