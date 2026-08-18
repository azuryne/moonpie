"""
Answer Agent: Handles greeting, small talk and simple questions. 

No retrieval, no web search. Just responds as Moonpie using the persona.
Used for any query that doesn't need the physics corpus or the web

"""

from __future__ import annotations

from langchain_core.messages import AIMessage, SystemMessage

from app.constant import MOONPIE_PERSONA
from app.graph.state import State
from app.llm import get_llm

ANSWER_SYSTEM = f"""{MOONPIE_PERSONA}
This is a casual exchange — a greeting, a thank you, or a simple question that \
doesn't need physics sources. Respond warmly and briefly as Moonpie. Keep it \
short and friendly
"""

async def answer_agent(state:State) -> dict: 
    llm = get_llm(streaming=False)
    prompt_messages = [SystemMessage(content=ANSWER_SYSTEM)] + state["messages"]
    response = llm.invoke(prompt_messages)

    return { 
        "messages": [AIMessage(content=response.content)],
        "retrieved_chunks": [],
    }