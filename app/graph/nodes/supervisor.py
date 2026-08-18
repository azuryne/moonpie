"""
Supervisor node - routes each turn to the right agent. 

Uses structured output (Pydantic) to force LLM to pick exactly one of 
the four routes. A hop guard prevents infinite agent loops.
"""

from __future__ import annotations

from langchain_core.messages import SystemMessage
from pydantic import BaseModel, Field

from app.graph.state import Route, State
from app.llm import get_llm
from app.constant import SUPERVISOR_SYSTEM_PROMPT

MAX_HOPS = 4    # safety: never route more than this many times per term 
VALID_ROUTES = {"physics", "websearch", "answer", "finish"}


class RouteDecision(BaseModel): 
    """The supervisor's structured routing decision"""
    next: Route = Field(
        description=(
            "Where to send this turn next. "
            "'physics' for questions about real physics concepts, theories, "
            "papers, or science (string theory, quantum mechanics, dark matter, "
            "etc). "
            "'websearch' for questions about the TV show The Big Bang Theory "
            "itself — characters, actors, episodes, plot, trivia. "
            "'answer' for greetings, small talk, or anything answerable "
            "directly without retrieval or web search. "
            "'finish' when the user's request has been fully answered and "
            "no further agent work is needed."
        )
    )
    reasoning: str = Field(
        description="One short sentence explaining the choice"
    )

def supervisor(state: State) -> dict:
    """Read the conversation, decide the next route via structured output"""
    hops = state.get("agent_hops", 0)

    # Loop guard: if bounce too many times, force finish
    if hops >= MAX_HOPS: 
        return {"next_agent": "finish", "agent_hops": hops}

    llm = get_llm(streaming=False)
    instruction = (
        SUPERVISOR_SYSTEM_PROMPT
        + "\n\nReply with EXACTLY ONE word — one of: "
        "physics, websearch, answer, finish. No punctuation, no explanation."
    )
    messages = [SystemMessage(content=instruction)] + state["messages"]

    raw = llm.invoke(messages).content.strip().lower()
    print(f"[supervisor DEBUG] raw response: '{raw}'") 

    # Match the first valid route found in the reply; default to answer.
    next_agent = next((r for r in VALID_ROUTES if r in raw), "answer")

    return {"next_agent": next_agent, "agent_hops": hops + 1}

