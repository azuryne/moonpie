"""
Core LLM node. 

Assemble optimizes context:
    1. System prompt
    2. Running summary of old messages if exist
    3. Trimmed recent messages (last N tokens)

Then invokes the model 
"""

import logging

from langchain_core.messages import SystemMessage
from langchain_core.messages.utils import (
    count_tokens_approximately,
    trim_messages,
)

from app.config import settings
from app.constant import SYSTEM_PROMPT
from app.llm import get_llm

logger = logging.getLogger(__name__)

model = get_llm(streaming=True)

async def call_model(state:dict) -> dict: 
    """
    Assemble optimzied context to be sent to LLM 

    Context sent to the model: 
        [system prompt] + [summary if exist] + [trimmed recent messages]

    The full message history stays in the checkpoint
    Only a trimmed version is sent to the LLM
    """
    messages = state["messages"]
    summary = state.get("summary", "")
    print(f"=== CALL MODEL: {len(messages)} messages, summary: '{summary[:50] if summary else 'empty'}'")

    context = [SystemMessage(content=SYSTEM_PROMPT)]

    logger.info(f"SUMMAR IN call_model: {summary}")

    if summary:
        context.append(
            SystemMessage(
                content=(
                    "The following is context from earlier in this conversation. "
                    "Use it naturally without mentioning that you have a summary. "
                    "Never say 'based on our summary' or 'I see our earlier conversation'. "
                    "Just know this information:\n\n"
                    f"{summary}"
                )
            )
        )
    
    recent = trim_messages(
        messages, 
        strategy="last",
        max_tokens=settings.MAX_RECENT_TOKENS,
        token_counter=count_tokens_approximately,
        start_on="human", 
        end_on=("human", "tool")
    )
    context.extend(recent)

    response = await model.ainvoke(context)
    logger.info(f"Messages count: {len(messages)}")
    logger.info(f"Summary: '{summary}'")
    logger.info(f"Last message: '{messages[-1].content if messages else 'none'}'")
    return {"messages": [response]}