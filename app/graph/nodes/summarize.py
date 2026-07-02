"""
Summarization node.

When message count exceeds SUMMARY_THRESHOLD:
  1. Compress old messages into a running summary
  2. Delete summarized messages via RemoveMessage
  3. Keep last KEEP_RECENT_COUNT messages verbatim

Old messages still exist in earlier checkpoints.
"""

import logging

from langchain_core.messages import HumanMessage, RemoveMessage

from app.config import settings
from app.constant import SUMMARIZE_PROMPT, SUMMARIZE_UPDATE_PROMPT
from app.llm import get_llm

logger = logging.getLogger(__name__)

summarizer = get_llm(streaming=False)

def should_summarize(state: dict) -> str: 
    """
    Conditional edge that routes based on message count.

    Returns 'summarize' if messages exceed threshold,
    '__end__' otherwise. Called after every call_model turn.
    """

    if len(state["messages"]) > settings.SUMMARY_THRESHOLD:
        return "summarize"
    return "__end__"

async def summarize_conversation(state: dict) -> dict: 
    """
    Compress old messages into a running summary. 

    Keeps the last KEEP_RECENT_COUNT messages verbatim 
    Everything older gets summarized by the LLM and the messages items are deleted
    from state via RemoveMessage. 

    The summary is stored in state['summary'] for future context assembly.
    """
    messages = state["messages"]
    existing_summary = state.get("summary", "")

    old_messages = messages[:-settings.KEEP_RECENT_COUNT]
    print("aaa: ", old_messages[-1])
    print("bbb", type(old_messages))
    if not old_messages:
        return {}
    
    old_text = "\n".join(
        f"{m.type}: {m.content}" for m in old_messages
        if hasattr(m, "content") and m.content
    )

    if existing_summary: 
        prompt = SUMMARIZE_UPDATE_PROMPT.format(
            existing_summary=existing_summary, 
            old_text=old_text
        )
    else: 
        prompt = SUMMARIZE_PROMPT.format(
            old_text=old_text
        )

    summary_response = await summarizer.ainvoke([HumanMessage(content=prompt)])
    logger.info(f"Summarization triggered. Old messages: {len(old_messages)}")
    logger.info(f"New summary: '{summary_response.content}'")

    delete_message = [RemoveMessage(id=m.id) for m in old_messages]
    print("ccc", delete_message)

    return { 
        "summary": summary_response.content, 
        "messages": delete_message
    }
